from flask import Blueprint, request, jsonify, current_app
from functools import wraps
import jwt
from services.ml_service import predict_sentiment
from models import db, User, Hotel, Review # Import db and models
import datetime

user_bp = Blueprint('user_bp', __name__)

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'x-access-token' in request.headers:
            token = request.headers['x-access-token']
        
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        
        try:
            # Decode with the secret key from app config
            data = jwt.decode(token, current_app.config['JWT_SECRET_KEY'], algorithms=["HS256"])
            # Fetch the actual user object
            current_user_obj = User.query.get(data['user_id'])
            if not current_user_obj:
                return jsonify({'message': 'User not found!'}), 401
            kwargs['current_user'] = current_user_obj
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired!'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Token is invalid!'}), 401
        
        return f(*args, **kwargs)
    return decorated

@user_bp.route('/api/hotels', methods=['GET'])
@token_required
def get_hotels(current_user):
    hotels = Hotel.query.all()
    hotels_data = []
    for hotel in hotels:
        hotels_data.append({
            'id': hotel.id,
            'name': hotel.name,
            'location': hotel.location,
            'description': hotel.description,
            'average_rating': hotel.average_rating
        })
    return jsonify(hotels_data)

@user_bp.route('/api/user/profile', methods=['GET'])
@token_required
def get_user_profile(current_user):
    return jsonify({
        'id': current_user.id,
        'username': current_user.username,
        'email': current_user.email,
        'role': current_user.role,
        'created_at': current_user.created_at.isoformat() if current_user.created_at else None
    })

@user_bp.route('/api/reviews/add', methods=['POST'])
@token_required
def add_review(current_user):
    data = request.get_json()
    hotel_id = data.get('hotel_id')
    rating = data.get('rating') # New: Assuming rating is sent from frontend
    comment = data.get('comment') # Renamed from review_text to align with model

    if not hotel_id or not rating or not comment:
        return jsonify({'message': 'Missing hotel_id, rating, or comment'}), 400

    hotel = Hotel.query.get(hotel_id)
    if not hotel:
        return jsonify({'message': 'Hotel not found'}), 404

    # Predict sentiment
    sentiment = predict_sentiment(comment)

    new_review = Review(
        user_id=current_user.id,
        hotel_id=hotel_id,
        rating=rating,
        comment=comment,
        sentiment=sentiment
    )
    
    db.session.add(new_review)
    db.session.commit()

    # Optional: Update average rating for the hotel
    # This might be more complex, consider a separate service or trigger if performance is key
    # For now, let's keep it simple and assume average rating update logic is handled elsewhere or not critical for initial setup.

    return jsonify({'message': 'Review added successfully', 'sentiment': sentiment}), 201

@user_bp.route('/api/user/reviews', methods=['GET'])
@token_required
def get_user_reviews(current_user):
    reviews = db.session.query(Review, Hotel.name)\
                .join(Hotel, Review.hotel_id == Hotel.id)\
                .filter(Review.user_id == current_user.id)\
                .order_by(Review.created_at.desc())\
                .all()

    reviews_data = []
    for review, hotel_name in reviews:
        reviews_data.append({
            'id': review.id,
            'hotel_name': hotel_name,
            'rating': review.rating,
            'comment': review.comment,
            'sentiment': review.sentiment,
            'created_at': review.created_at.isoformat()
        })
    return jsonify(reviews_data)

@user_bp.route('/api/user/dashboard', methods=['GET'])
@token_required
def get_user_dashboard(current_user):
    sentiment_distribution = db.session.query(Review.sentiment, db.func.count(Review.id))\
                                   .filter(Review.user_id == current_user.id)\
                                   .group_by(Review.sentiment)\
                                   .all()
    
    sentiment_data = {s.sentiment: count for s, count in sentiment_distribution}

    return jsonify({'sentiment_distribution': sentiment_data})
