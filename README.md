# Job Application Tracker

## 1. Introduction

The Job Application Tracker is a Python application developed using MongoDB. The purpose of this project is to help users manage and keep track of their job applications in one place.

The application allows users to store company information, add job applications, update application details, and monitor the status of each application.

It uses MongoDB to store the information in two collections: `companies` and `applications`.

## 2. Technologies Used

- Python
- MongoDB
- PyMongo

## 3. Main Features

### Company Management

The application allows users to:

- Add a new company.
- View all companies.
- Update company information.
- Delete a company if it does not have any linked job applications.

Company information includes the company name, website, email address, and phone number.

### Job Application Management

The application allows users to:

- Add a new job application.
- View all job applications.
- Update an existing application.
- Delete an application.

Each application contains information such as the job title, company reference, status, application date, deadline, and contact details.

### Application Status and Expiration

Applications can have different statuses:

- Interested
- Preparing
- Applied
- Interview
- Rejected
- Accepted
- Expired

Applications with the statuses Interested, Preparing, or Applied are automatically marked as Expired when their deadline has passed.

The expiration check runs when the application starts and when applications are added, viewed, or updated.

## 4. Database Structure

The project uses a MongoDB database named `job_tracker`.

It contains two collections:

### Companies Collection

The `companies` collection stores information about companies.

| Field | Data type | Description |
|---|---|---|
| `_id` | ObjectId | Unique company identifier |
| `company_name` | String | Name of the company |
| `website` | String | Company website |
| `email` | String | Company email address |
| `phone` | String | Company phone number |

### Applications Collection

The `applications` collection stores job application information.

| Field | Data type | Description |
|---|---|---|
| `_id` | ObjectId | Unique application identifier |
| `job_title` | String | Position applied for |
| `company_id` | ObjectId | Reference to a company |
| `status` | String | Current application status |
| `application_date` | Date | Date of application |
| `deadline` | Date | Application deadline |
| `contact` | Object | Embedded contact information |
| `contact.name` | String | Contact person's name |
| `contact.email` | String | Contact person's email address |

The `contact` field is an embedded document containing the contact person's name and email address.

## 5. Entity Relationship Diagram (ER Diagram)

The following diagram illustrates the database structure and the relationship between the two collections.

![Job Application Tracker ER Diagram](docs/er-diagram.png)

The database has a one-to-many relationship between `companies` and `applications`.

One company can have multiple job applications, but each application is connected to one company.

The relationship is created using the `company_id` field in the `applications` collection. This field stores the company's `_id` value from the `companies` collection.

The `contact` field is an embedded object inside the `applications` collection. This allows contact information to be stored directly within each application document.

## 6. How to Run the Application

### Requirements

- Python installed on your computer.
- MongoDB Server installed and running.
- PyMongo library installed.

### Installation

Install PyMongo using:

```bash
py -m pip install pymongo
```

### Start MongoDB

Make sure the MongoDB Server is running on your computer.

The application connects to MongoDB using:

```python
mongodb://localhost:27017/
```

### Run the Application

Open a terminal in the project folder and run:

```bash
py job_application_tracker.py
```

The main menu will appear, allowing you to manage companies and job applications.

## 7. Project Structure

```text
MongoDB-Job-Tracker/
│
├── job_application_tracker.py
├── README.md
└── docs/
    └── er-diagram.png
```

## 8. Conclusion

This project helped me practise using MongoDB with Python and understand how to work with multiple collections and ObjectId references.

I also learned how to implement CRUD operations, manage relationships between documents, and use MongoDB data in a Python application.

The Job Application Tracker provides a simple way to organise company information and follow the progress of job applications.