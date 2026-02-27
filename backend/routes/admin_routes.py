from flask import Blueprint, request, jsonify, Response, current_app
from functools import wraps
import jwt
from models import db, User, Hotel, Review # Import db and models
import csv
import io
import datetime # Import datetime for token expiration

admin_bp = Blueprint('admin_bp', __name__)

def admin_token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'x-access-token' in request.headers:
            token = request.headers['x-access-token']
        
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        
        try:
            data = jwt.decode(token, current_app.config['JWT_SECRET_KEY'], algorithms=["HS256"])
            current_user_obj = User.query.get(data['user_id'])
            
            if not current_user_obj or current_user_obj.role != 'admin':
                return jsonify({'message': 'Admin access required!'}), 403
            
            kwargs['current_user'] = current_user_obj
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired!'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Token is invalid!'}), 401
        
        return f(*args, **kwargs)
    return decorated

@admin_bp.route('/api/admin/users', methods=['GET'])
@admin_token_required
def get_all_users(current_user):
    users = User.query.all()
    users_data = []
    for user in users:
        users_data.append({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role,
            'created_at': user.created_at.isoformat() if user.created_at else None 
        })
    return jsonify(users_data)

@admin_bp.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
@admin_token_required
def delete_user(current_user, user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': 'User deleted successfully'})

@admin_bp.route('/api/admin/hotels', methods=['GET', 'POST'])
@admin_token_required
def manage_hotels(current_user):
    if request.method == 'POST':
        data = request.get_json()
        name = data.get('name')
        location = data.get('location')
        description = data.get('description') # Assuming description can be added
        
        if not name or not location:
            return jsonify({'message': 'Missing hotel name or location'}), 400

        existing_hotel = Hotel.query.filter_by(name=name).first()
        if existing_hotel:
            return jsonify({'message': 'Hotel with this name already exists'}), 409

        new_hotel = Hotel(name=name, location=location, description=description)
        db.session.add(new_hotel)
        db.session.commit()
        return jsonify({'message': 'Hotel added successfully', 'id': new_hotel.id}), 201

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

@admin_bp.route('/api/admin/reviews', methods=['GET'])
@admin_token_required
def get_all_reviews(current_user):
    reviews = db.session.query(Review, User.username, Hotel.name)\
                .join(User, Review.user_id == User.id)\
                .join(Hotel, Review.hotel_id == Hotel.id)\
                .order_by(Review.created_at.desc())\
                .all()

    reviews_data = []
    for review, username, hotel_name in reviews:
        reviews_data.append({
            'id': review.id,
            'username': username,
            'hotel_name': hotel_name,
            'rating': review.rating,
            'comment': review.comment,
            'sentiment': review.sentiment,
            'created_at': review.created_at.isoformat()
        })
    return jsonify(reviews_data)

@admin_bp.route('/api/admin/reviews/export', methods=['GET'])
@admin_token_required
def export_reviews(current_user):
    reviews_with_details = db.session.query(Review, User.username, Hotel.name)\
                                 .join(User, Review.user_id == User.id)\
                                 .join(Hotel, Review.hotel_id == Hotel.id)\
                                 .all()

    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['ID', 'Username', 'Hotel', 'Rating', 'Comment', 'Sentiment', 'Timestamp'])
    
    # Write rows
    for review, username, hotel_name in reviews_with_details:
        writer.writerow([review.id, username, hotel_name, review.rating, review.comment, review.sentiment, review.created_at.isoformat()])
    
    output.seek(0)
    
    return Response(output.getvalue(), mimetype="text/csv", headers={"Content-Disposition":"attachment;filename=reviews.csv"})

@admin_bp.route('/api/admin/dashboard', methods=['GET'])
@admin_token_required
def get_admin_dashboard(current_user):
    # Sentiment distribution
    sentiment_distribution = db.session.query(Review.sentiment, db.func.count(Review.id))\
                                   .group_by(Review.sentiment)\
                                   .all()
    
    sentiment_data = {s: count for s, count in sentiment_distribution}
    
    # Reviews per hotel
    reviews_per_hotel = db.session.query(Hotel.name, db.func.count(Review.id))\
                                  .outerjoin(Review)\
                                  .group_by(Hotel.name)\
                                  .all()
    
    reviews_per_hotel_data = {name: count for name, count in reviews_per_hotel}
    
    return jsonify({
        'sentiment_distribution': sentiment_data,
        'reviews_per_hotel': reviews_per_hotel_data
    })
