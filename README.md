# Student Management REST API

## Project Description
A Python REST API for managing student records using Flask and SQLite.

## Technologies Used
- Python
- Flask
- SQLite
- REST API

## Features
- Add Student
- View Students
- Update Student
- Delete Student
- API Key Authentication

## Installation

Install dependencies:

pip install -r requirements.txt

## Run Project

python app.py

## API Authentication

Use the header:

X-API-Key: student123

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Home |
| POST | /students | Add student |
| GET | /students | View students |
| GET | /students/1 | View one student |
| PUT | /students/1 | Update student |
| DELETE | /students/1 | Delete student |