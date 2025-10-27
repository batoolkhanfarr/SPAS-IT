# SPAS - Smart Projects Archiving System
## (Smart Projects Archiving System for the Information Technology Faculty)

### Project Overview

*SPAS* is a smart, unified web-based archiving system developed to preserve and showcase past graduation projects from the *Information Technology Faculty*. The primary goal is to address the lack of a centralized repository, ensuring that valuable academic work is safely stored, easily accessible, and leveraged to foster future innovation while maintaining academic integrity.

### Key Features

SPAS offers a suite of advanced features designed to enhance the academic experience:

* *[span_0](start_span)[span_1](start_span)AI-Driven Similarity Detection:* Allows users (students and supervisors) to check a new project abstract against the database to identify related ideas and *prevent project duplication*[span_0](end_span)[span_1](end_span).
* *[span_2](start_span)Hybrid Search:* Provides an intelligent search feature that combines *keyword-based search with semantic search*[span_2](end_span) [span_3](start_span)to deliver more relevant and meaningful results[span_3](end_span).
* *[span_4](start_span)[span_5](start_span)Role-Based Access Control (RBAC):* Assigns specific permissions for *Admin, **Supervisor, and **Student* roles to ensure secure and tailored system use[span_4](end_span)[span_5](end_span).
    * *[span_6](start_span)Students* can access project details (name and abstract)[span_6](end_span).
    * *[span_7](start_span)[span_8](start_span)Supervisors* have full access to project information and can manage their supervised projects[span_7](end_span)[span_8](end_span).
* *[span_9](start_span)Centralized Repository:* Archives projects with full details, including *title, abstract, and technologies used*[span_9](end_span).

### Technologies Used (Tech Stack)

The system is built on a robust three-tier architecture, utilizing modern web development technologies for efficiency and scalability:

| Component | Technology / Tool | Purpose |
| :--- | :--- | :--- |
| *Backend Framework* | *Django (Python)* | Handles the business logic, URL routing, user authentication, and serving the application. |
| *Relational Database* | *SQLite* | [span_10](start_span)Stores core data such as user accounts, project metadata, and submission details[span_10](end_span). |
| *Vector Database* | *Pinecone Vector DB* | [span_11](start_span)Powers the advanced *AI search and similarity detection* functions[span_11](end_span). |
| *Frontend* | *HTML5, JavaScript, CSS3* | [span_12](start_span)Builds the responsive user interfaces, including the landing page and login interface[span_12](end_span). |
| *CSS Preprocessor* | *Sass* | Used for writing maintainable, organized, and scalable styles for the system's interface. |

### Development Methodology

The project followed a structured development approach, including a comprehensive system analysis phase supported by:

* [span_13](start_span)Data Flow Diagrams (*DFD*)[span_13](end_span)
* [span_14](start_span)[span_15](start_span)Use Case Diagrams and Descriptions[span_14](end_span)[span_15](end_span)
* [span_16](start_span)[span_17](start_span)Sequence Diagrams[span_16](end_span)[span_17](end_span)
* [span_18](start_span)Entity Relationship Diagrams (*ERD*) for database design[span_18](end_span)

### Local Installation & Setup

To get a local copy up and running, follow these simple steps:

1.  *Clone the repository:*
    bash
    git clone [Your Repository Link]
    cd SPAS-IT
    
2.  *Set up the Python environment (Virtual Environment recommended):*
    bash
    python -m venv venv
    source venv/bin/activate  # On Windows use `venv\Scripts\activate`
    
3.  *Install Django and other dependencies:*
    bash
    pip install -r requirements.txt 
    
4.  *Configure Environment Variables:*
    Create a .env file to store secret keys, especially your Pinecone API key, which is crucial for the similarity and search features.
5.  *Run Migrations (Database Setup):*
    bash
    python manage.py makemigrations 
    python manage.py migrate 
    
6.  *Create a Superuser (Admin Account):*
    bash
    python manage.py createsuperuser
    
7.  *Run the Django server:*
    bash
    python manage.py runserver 
    
The system should now be accessible at http://127.0.0.1:8000/.

### Project Team

* *Students/Developers:* Batool Hamam, Donya Ghawadreh, Shaymaa Kmail
* *Supervisor:* Mr. Ra’fat Amarneh
