# Intelligent Entity Search & Scoring System

A professional web application designed for high-performance entity retrieval and ranking. This system is built using **Spring Boot 3** and is architected to integrate with a **Python-based AI scoring engine** for fuzzy matching.

---

## Core Concept
The project solves the problem of finding the "best match" in a dataset. Instead of simple keyword matching, the system is designed to rank results by relevance, calculating a **match percentage** for every person or company in the database.

---

## System Architecture & Design Patterns

The application follows a **decoupled 3-tier architecture**, ensuring that the UI, the business logic, and the data scoring remain independent.

### Key Technical Implementations
*   **Strategy Pattern (Interface-based Design):** The data layer is abstracted through an `EntryRepository` interface. This allows seamless switching between **CSV**, **SQL Databases (JPA)**, and **External APIs** without touching the business logic.
*   **RESTful Service Layer:** A clean API design that serves JSON data to the frontend, making the backend compatible with web, mobile, or third-party integrations.
*   **Asynchronous Processing:** The frontend utilizes non-blocking `fetch` calls to provide a smooth, modern user experience.

---

## Tech Stack

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **Backend** | **Java 17 / Spring Boot 3** | Core logic, API routing, and service orchestration. |
| **Frontend** | **Vanilla JS (ES6+) / CSS3** | Minimalist UI with real-time filtering and dynamic rendering. |
| **Data Engine** | **OpenCSV** | Robust parsing for initial flat-file datasets. |
| **Integration** | **Python / FastAPI** | (In Dev) External service for fuzzy search and similarity scoring. |
| **Build Tool** | **Maven** | Dependency management and build automation. |

---

## Data Flow: How it Works

1.  **Search Input:** The user enters a name or company in the **Indigo-themed** UI.
2.  **API Request:** The frontend sends a request to the Spring Boot `/api/entries/search` endpoint.
3.  **Scoring Logic:**
    *   *Current:* The system filters data based on the repository implementation.
    *   *Future:* Spring Boot forwards the request to a **Python Scoring Script**. The script runs a similarity algorithm (e.g., Levenshtein) and returns a score (0.0 to 1.0).
4.  **Sorting & Display:** Spring Boot sorts the results by the highest score, and the UI renders them with visual match indicators.

---

## Getting Started

### Prerequisites
- **JDK 17** or higher
- **Maven 3.6+**

### Installation & Run
1. **Clone the repository:**
   ```bash
   git clone [https://github.com/Kema1035/webseite.git](https://github.com/Kema1035/webseite.git)
