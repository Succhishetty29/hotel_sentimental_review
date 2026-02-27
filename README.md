# Sentiment Analysis of Hotel Reviews

This is a complete machine learning project for sentiment analysis of hotel reviews. The project includes a user module, an admin module, and a deep learning model for sentiment prediction.

## 1. Project Structure

```
hotel-sentiment-analysis/
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   ├── models/
│   │   ├── sentiment_model.h5
│   │   └── tokenizer.pkl
│   └── ...
├── frontend/
│   ├── user/
│   │   ├── dashboard.html
│   │   └── ...
│   ├── admin/
│   │   ├── dashboard.html
│   │   └── ...
│   └── static/
│       ├── css/
│       ├── js/
│       └── img/
├── database/
│   ├── hotel_review_analysis.sql
│   └── hotel_review.csv
├── ml_training/
│   └── Sentiment_Analysis_Training.ipynb
├── documentation/
│   ├── Project_Report.md
│   ├── SRS.md
│   ├── UML_Diagrams.md
│   └── DFD.md
└── README.md
```

## 2. Tech Stack

- **Backend:** Python, Flask
- **Frontend:** HTML, CSS, JavaScript, Bootstrap, Chart.js
- **Database:** MySQL
- **Machine Learning:** Scikit-learn, Pandas, NLTK

## 3. Setup and Execution

### 3.1. Prerequisites
- Python 3.8+
- MySQL Server
- Jupyter Notebook or JupyterLab

### 3.2. Database Setup
1.  Start your MySQL server.
2.  Create a new database named `hotel_review_analysis`.
3.  Import the `hotel_review_analysis.sql` file from the `database` directory into the newly created database. This will create the necessary tables and insert some sample data.

### 3.3. Backend Setup
1.  Navigate to the `backend` directory.
2.  Create a virtual environment: `python -m venv venv`
3.  Activate the virtual environment:
    - **Windows:** `venv\Scripts\activate`
    - **macOS/Linux:** `source venv/bin/activate`
4.  Install the required packages: `pip install -r requirements.txt`
5.  Start the Flask server: `python app.py`
    - The backend will be running at `http://127.0.0.1:5000`.

### 3.4. Frontend Setup
1.  Open the HTML files from the `frontend/user` and `frontend/admin` directories in your web browser.
2.  You can use a live server extension in your code editor (like VS Code) to serve the frontend files.

### 3.5. Model Training
1.  Navigate to the `ml_training` directory.
2.  Start Jupyter Notebook: `jupyter notebook`
3.  Open the `Sentiment_Analysis_Training.ipynb` notebook.
4.  Run all the cells in the notebook to train the model and save it to the `backend/models` directory.

## 4. How to Use the Application

### 4.1. User Module
1.  Open `frontend/user/register.html` to create a new user account.
2.  Open `frontend/user/login.html` to log in.
3.  After logging in, you will be redirected to the user dashboard where you can view your review analytics.
4.  You can navigate to other pages using the sidebar to add new reviews, view your submitted reviews, and manage your profile.

### 4.2. Admin Module
1.  Open `frontend/admin/login.html` to log in as an admin.
    - **Default admin credentials:**
        - **Email:** admin@example.com
        - **Password:** admin_password (Note: The application does not have password hashing implemented for simplicity. This should be added in a production environment.)
2.  After logging in, you will be redirected to the admin dashboard where you can view overall system analytics.
3.  You can navigate to other pages using the sidebar to manage users, hotels, and all reviews.

## 5. Documentation
All project documentation, including the project report, SRS, UML diagrams, and DFD, is available in the `documentation` directory.