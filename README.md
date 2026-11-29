# 🏨 **HOTEL RESERVATION SYSTEM**
### Enterprise Database Architecture, Concurrency Control & OLAP Analytics

[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14%2B-blue?style=for-the-badge&logo=postgresql)](https://www.postgresql.org/)
[![Python](https://img.shields.io/badge/Python-3.9%2B-yellow?style=for-the-badge&logo=python)](https://www.python.org/)
[![Pytest](https://img.shields.io/badge/Pytest-Passing-brightgreen?style=for-the-badge&logo=pytest)](https://pytest.org/)
[![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange?style=for-the-badge&logo=jupyter)](https://jupyter.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](https://opensource.org/licenses/MIT)

## 📌 Project Overview

This project is a production-grade, high-concurrency relational database management system designed for a multi-property hotel chain. It handles real-time room availability, booking transactions, and revenue analytics. The system is architected to prevent data anomalies and concurrency race conditions at the physical storage engine level, ensuring strict ACID compliance.

---

## 💼 Business Context

### 🎯 Problem Statement

Many hotel reservation systems still rely on application code to decide whether a room is free. The application reads availability, then writes the booking, and in the gap between those two steps another request can get in. When two agents or guests go for the last available room at the same moment, both checks pass and both bookings are saved. The result is a double-booking: a guest turned away at the front desk, compensation costs, and lasting damage to the hotel's reputation.

A second problem sits alongside this one. Management reports such as occupancy and revenue summaries are often run directly against the live booking tables. These long, heavy queries compete with customer transactions for resources and slow down the system guests are using to book.

### ✅ Expected Final Output

The project delivers an Enterprise Hotel Reservation System, built on PostgreSQL with a Python CLI, that:

1.  **Guarantees no double-booking.** Overlapping reservations for the same room are rejected by the database itself through an exclusion constraint and transactional row locking, so correctness holds even under simultaneous requests.
2.  **Handles concurrency cleanly.** When two users compete for the same room, one booking succeeds and the other receives a clear "room no longer available" response, with no corrupted or inconsistent data.
3.  **Keeps reporting off the booking path.** Occupancy and revenue reports run from indexed materialized views (or a separate reporting layer), so analytics no longer slow down live reservations.
4.  **Demonstrates the results.** Concurrent test sessions show the system blocking a double-booking, with the behaviour before and after the fix compared in the report.

---

## 🚀 Core Engineering Features

-   **Mathematical Double-Booking Prevention:** Utilizes PostgreSQL `EXCLUDE USING gist` on `daterange` types. This prevents overlapping reservations at the engine level, making race conditions impossible.
-   **ACID Compliance:** Booking logic is encapsulated in a PL/pgSQL Stored Procedure (`sp_make_reservation`). If the payment fails, the reservation rolls back automatically.
-   **OLAP Data Warehousing:** Implements a Star Schema (`Fact_Booking`, `Dim_Date`) to isolate heavy analytical reporting from the live booking system (OLTP).
-   **Automated Testing:** Includes a `pytest` suite that simulates race conditions to prove the database rejects double-bookings.

---

## ❓ Key Technical Questions

1. How can we mathematically prevent double-booking at the database engine level?
2. How do we normalize the schema to BCNF to eliminate data redundancies?
3. How can we ensure atomicity (ACID compliance) during the booking and payment process?
4. How can we implement a Data Warehouse to run fast OLAP (analytical) queries without slowing down the live booking system?

---

## 📁 Data Sources & Tech Stack

| Source | Description |
| :--- | :--- |
| `PostgreSQL 14+` | Relational Database Engine (OLTP & OLAP) |
| `pgAdmin 4` | Database Administration & Query Tool |
| `Python 3` | Application Layer (`psycopg2`, `pytest`, `pandas`, `sqlalchemy`) |
| `Jupyter / Seaborn` | Data Visualization & Business Intelligence |
| `draw.io` | EER Diagram Modeling |
| `FastAPI` | REST API Deployment Layer (Future) |

---

## 📊 System Implementation & EDA

Conducted using Python and SQL in the `app/` and `sql/` directories. We extracted **80,000+ real-world booking records** from Kaggle into our Data Warehouse for analytical processing.

### 📅 Concurrency Control in Action
*The Python CLI catching the `ExclusionViolation` when a user attempts to double-book a room, proving the database protects itself.*

---

## 📈 Business Intelligence & EDA Charts

Using our massive Kaggle dataset, we ran Exploratory Data Analysis (EDA) with Pandas and Seaborn across key performance metrics:

### Total Revenue by Hotel Property
*Diani Ocean Suites leads revenue generation at $43,060, followed by Maasai Mara Safari Lodge ($36,000), Mombasa Beach Resort ($33,175), and Nairobi City Hotel ($22,338).*
<div align="center">
  <img src="https://github.com/user-attachments/assets/f964ef84-0cfe-4de1-b159-bda65e6aba44" alt="Total Revenue by Hotel Property" width="700"/>
</div>

### Revenue Distribution by Room Type
*Private Safari Villas and Royal Penthouses yield the highest median revenue per booking, while Standard Garden View and Deluxe Ocean View provide steady baseline volume.*
<div align="center">
  <img src="https://github.com/user-attachments/assets/402e9aed-fafc-4da9-8aa5-5f660a7154df" alt="Revenue Distribution by Room Type" width="700"/>
</div>

### Seasonal Revenue Trends by Month
*Revenue peaks sharply during the Q4 holiday season (November–December) alongside a secondary spring peak in March–April.*
<div align="center">
  <img src="https://github.com/user-attachments/assets/9fdf0fdc-8ec0-4301-a18b-2d7d41fe3d1f" alt="Seasonal Revenue Trends by Month" width="700"/>
</div>

### Average Length of Stay by VIP Tier
*Diamond-tier guests record the longest average stay at ~8 days, nearly doubling the ~4-day average of Standard and Silver guests.*
<div align="center">
  <img src="https://github.com/user-attachments/assets/d5709fab-ffe8-42f6-9420-fd4031bc53f0" alt="Average Length of Stay by VIP Tier" width="700"/>
</div>

### Reservation Status Breakdown
*63.6% of reservations are completed and 27.3% remain confirmed, maintaining a low combined cancellation and no-show rate of 9.0%.*
<div align="center">
  <img src="https://github.com/user-attachments/assets/883e717d-a1db-4215-a17d-b8af50d6e274" alt="Reservation Status Breakdown" width="500"/>
</div>
---

## 🔍 Key Insights & Engineering Decisions

### Insight 1: Concurrency Control (GiST Exclusion Constraint)
- **The Problem:** Initial application-level checks in Python failed under high concurrency (race conditions).
- **The Solution:** Implemented a PostgreSQL `EXCLUDE USING gist` constraint on `daterange` types. This mathematically prevents overlapping confirmed reservations at the engine level, making double-booking impossible.

### Insight 2: Atomic Transactions (Stored Procedures)
- Mid-transaction failures (e.g., room booked, but payment fails) were mitigated by encapsulating the booking logic in a PL/pgSQL Stored Procedure (`sp_make_reservation`). If one step fails, the entire transaction rolls back.

### Insight 3: OLTP/OLAP Separation (Data Warehousing)
- By implementing a Star Schema (`Fact_Booking`, `Dim_Date`) and loading it automatically via ETL inside the Stored Procedure, reporting queries no longer compete with live booking transactions.

---

## 🗺️ Milestone Roadmap (1–6)

To demonstrate mastery of advanced database concepts, the system evolves continuously across six distinct milestones:

- [x] **Milestone 1: Data Modeling & Relational Foundations**
  - EER Specialization and BCNF Normalization.
  - Implementation of the GiST `EXCLUDE` constraint to prevent double bookings.
- [x] **Milestone 2: Query Systems & Application Integration**
  - Python CLI with parameterized queries (SQLi prevention).
  - PL/pgSQL Stored Procedures, Triggers, and Views.
  - Automated Pytest suite verifying constraint enforcement.
- [x] **Milestone 3: Conceptual Design & Schema Optimization**
  - Formal functional dependency analysis and decomposition proofs.
- [x] **Milestone 4: Storage, Indexing & Query Optimization**
  - Query execution plan analysis (`EXPLAIN ANALYZE`) on 80,000+ Kaggle rows.
  - Strategic B-Tree and GiST indexing for performance tuning.
- [x] **Milestone 5: Transactions, Concurrency & System Reliability**
  - Simulating high-concurrency race conditions using Python threading.
  - Deadlock handling and recovery analysis.
- [x] **Milestone 6: Distributed Systems & Data Warehousing**
  - Full ETL pipeline into a Star Schema.
  - Advanced OLAP analytics and CRISP-DM data mining integration.

---

## 🚀 Quick Start Guide

### 1. Database Setup
1. Open pgAdmin 4 and create a database named `hotel_enterprise`.
2. Execute the SQL scripts in the `sql/01_ddl/` folder in numerical order.
3. Run the seed data: `sql/02_dml/01_seed_data.sql`.
4. Run the procedures: `sql/03_procedures/01_stored_procedures.sql` and `02_triggers_and_views.sql`.

### 2. Application Setup
```bash
# Clone the repository
git clone [https://github.com/Mohammed-Abdi-Farhan/Hotel-Reservation-System.git](https://github.com/Mohammed-Abdi-Farhan/Hotel-Reservation-System.git)
cd Hotel-Reservation-System

# Create and activate virtual environment
python -m venv venv
source venv/Scripts/activate  # On Windows

# Install dependencies
pip install -r requirements.txt
