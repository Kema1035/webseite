# Entity Search System (Spring Boot & Python Integration)

A web-based search platform designed for entity matching and retrieval. The system is built to handle person and company data, ranking results based on relevance using fuzzy search algorithms and external data sources like Wikidata.

## Project Overview
The main goal of this project is to provide a unified interface for searching across distributed data sources. It decouples the frontend presentation from the heavy scoring and data-fetching logic, allowing for flexible integration of different search strategies.

### Key Features
*   **Multi-Source Search:** Supports local datasets (CSV) and external Knowledge Graphs (Wikidata).
*   **Relevance Scoring:** Implements string similarity algorithms (like Levenshtein) to handle typos and partial matches.
*   **Modular Backend:** Interface-based architecture allows switching between file-based storage, SQL databases, and external APIs without changing the business logic.
*   **Clean UI:** Minimalist search interface with detailed views for each entity.

## Technical Stack
*   **Backend:** Java 17, Spring Boot 3
*   **Frontend:** Vanilla JavaScript (ES6+), HTML5, CSS3
*   **Data Processing:** OpenCSV, Python (for advanced scoring/NLP tasks)
*   **External Integration:** Wikidata API
*   **Build Tool:** Maven

## Architecture & Data Flow
The application follows a standard N-tier architecture to ensure maintainability:

1.  **Client:** Sends search queries via REST calls (fetch API).
2.  **API Layer (Spring Boot):** Handles request routing and provides JSON responses.
3.  **Service Layer:** Orchestrates data retrieval and applies filtering/sorting.
4.  **Data Layer:** Abstracted via repositories. Currently supports CSV, with ongoing integration for a Python-based scoring microservice and Wikidata lookup.

## Setup & Installation

### Prerequisites
*   Java 17 or higher
*   Maven 3.6+

### Local Development
1. Clone the repository:
   ```bash
   git clone [https://github.com/Kema1035/webseite.git](https://github.com/Kema1035/webseite.git)
