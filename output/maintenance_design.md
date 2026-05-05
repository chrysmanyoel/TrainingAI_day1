**Database Design and CRUD Logic for Hardware Maintenance System**

### Task 1 — Table Definitions

**Table 1: hardware**

| Column Name | Data Type | Constraints / Description |
| :--- | :--- | :--- |
| id | INT (Primary Key) | Auto-increment, Unique Identifier |
| hardware_type | VARCHAR(50) | e.g., Laptop, Desktop, Server |
| brand | VARCHAR(100) | Manufacturer brand |
| model | VARCHAR(100) | Specific model name |
| serial_number | VARCHAR(255) | Unique hardware serial number |
| location | VARCHAR(100) | Physical location of the asset |
| status | VARCHAR(50) | e.g., Active, Decommissioned, In Repair |
| created_at | TIMESTAMP | Record creation timestamp |
| updated_at | TIMESTAMP | Last update timestamp |

**Table 2: technicians**

| Column Name | Data Type | Constraints / Description |
| :--- | :--- | :--- |
| id | INT (Primary Key) | Auto-increment, Unique Identifier |
| name | VARCHAR(255) | Technician's full name |
| email | VARCHAR(255) | Technician's contact email |
| phone | VARCHAR(50) | Technician's contact phone number |
| specialization | VARCHAR(100) | e.g., OS Repair, BIOS Flashing, Component Replacement |
| is_available | BOOLEAN | True if the technician is currently available |
| created_at | TIMESTAMP | Record creation timestamp |
| updated_at | TIMESTAMP | Last update timestamp |

**Table 3: maintenance_records**

| Column Name | Data Type | Constraints / Description |
| :--- | :--- | :--- |
| id | INT (Primary Key) | Auto-increment, Unique Ticket ID |
| hardware_id | INT (Foreign Key) | References hardware.id |
| issue_description | TEXT | Description of the fault (e.g., "Laptop tidak bisa booting") |
| status | VARCHAR(50) | Workflow status (Reported, Assigned, In Progress, Completed, etc.) |
| reported_at | TIMESTAMP | Time the issue was first reported |
| resolved_at | TIMESTAMP | Time the maintenance was completed |
| technician_id | INT (Foreign Key) | References technicians.id |
| notes | TEXT | Detailed notes, RCA, and parts replaced |
| created_at | TIMESTAMP | Record creation timestamp |
| updated_at | TIMESTAMP | Last modification timestamp |

---

### Task 2 — CRUD Functions (Pseudo-code)

#### Functions for `hardware` Table

**1. create\_hardware**
*   **Input Parameters:** hardware\_type, brand, model, serial\_number, location, status
*   **Logic:**
    1.  Generate a new unique ID for the hardware record.
    2.  Insert the input values along with the current timestamp for `created_at`.
    3.  Set `updated_at` to the current time.
    4.  Return the newly created hardware ID.

**2. get\_hardware\_by\_id**
*   **Input Parameters:** id (Hardware ID)
*   **Logic:**
    1.  Query the `hardware` table where `id` equals the input ID.
    2.  If a record is found, return the entire record.
    3.  If no record is found, return null/error message.

**3. get\_all\_hardware**
*   **Input Parameters:** location (Optional filter), status (Optional filter)
*   **Logic:**
    1.  Select all records from the `hardware` table.
    2.  Apply filtering based on input parameters:
        *   IF `location` is provided, WHERE `location` = input\_location.
        *   IF `status` is provided, AND `location` is provided, add AND `status` = input\_status to the WHERE clause.
    3.  Return the resulting list of hardware records.

**4. update\_hardware**
*   **Input Parameters:** id (Hardware ID), hardware\_type (Optional), brand (Optional), model (Optional), serial\_number (Optional), location (Optional), status (Optional)
*   **Logic:**
    1.  Check if the hardware with the given ID exists. IF NOT, return Error.
    2.  UPDATE the `hardware` table, setting the specified fields to the new values.
    3.  Set `updated_at` to the current time.
    4.  Return success status.

**5. delete\_hardware**
*   **Input Parameters:** id (Hardware ID)
*   **Logic:**
    1.  Check if the hardware with the given ID exists. IF NOT, return Error.
    2.  DELETE the record from the `hardware` table where `id` equals the input ID.
    3.  Return success status.

#### Functions for `technicians` Table

**1. create\_technician**
*   **Input Parameters:** name, email, phone, specialization, is\_available
*   **Logic:**
    1.  Generate a new unique ID for the technician record.
    2.  Insert the input values along with the current timestamp for `created_at`.
    3.  Set `updated_at` to the current time.
    4.  Return the newly created technician ID.

**2. get\_technician\_by\_id**
*   **Input Parameters:** id (Technician ID)
*   **Logic:**
    1.  Query the `technicians` table where `id` equals the input ID.
    2.  If a record is found, return the entire record.
    3.  If no record is found, return null/error message.

**3. get\_all\_technicians**
*   **Input Parameters:** specialization (Optional filter), is\_available (Optional filter)
*   **Logic:**
    1.  Select all records from the `technicians` table.
    2.  Apply filtering based on input parameters:
        *   IF `specialization` is provided, WHERE `specialization` = input\_specialization.
        *   IF `is_available` is provided, AND `specialization` is provided, add AND `is_available` = input\_is\_available to the WHERE clause.
    3.  Return the resulting list of technician records.

**4. update\_technician**
*   **Input Parameters:** id (Technician ID), name (Optional), email (Optional), phone (Optional), specialization (Optional), is\_available (Optional)
*   **Logic:**
    1.  Check if the technician with the given ID exists. IF NOT, return Error.
    2.  UPDATE the `technicians` table, setting the specified fields to the new values.
    3.  Set `updated_at` to the current time.
    4.  Return success status.

**5. delete\_technician**
*   **Input Parameters:** id (Technician ID)
*   **Logic:**
    1.  Check if the technician with the given ID exists. IF NOT, return Error.
    2.  DELETE the record from the `technicians` table where `id` equals the input ID.
    3.  Return success status.

#### Functions for `maintenance_records` Table

**1. create\_maintenance\_record**
*   **Input Parameters:** hardware\_id, issue\_description, status, reported\_at, technician\_id, notes
*   **Logic:**
    1.  Validate that `hardware_id` and `technician_id` exist.
    2.  Validate that `status` is one of the defined workflow states.
    3.  Generate a new unique ID for the maintenance record.
    4.  Insert the input values along with the current timestamp for `created_at`.
    5.  Set `updated_at` to the current time.
    6.  Return the newly created maintenance record ID.

**2. get\_maintenance\_record\_by\_id**
*   **Input Parameters:** id (Maintenance Record ID)
*   **Logic:**
    1.  Query the `maintenance_records` table where `id` equals the input ID.
    2.  If a record is found, return the entire record.
    3.  If no record is found, return null/error message.

**3. get\_all\_maintenance\_records**
*   **Input Parameters:** status (Optional filter), reported\_after (Optional filter), resolved\_before (Optional filter)
*   **Logic:**
    1.  Select all records from the `maintenance_records` table.
    2.  Apply filtering based on input parameters:
        *   IF `status` is provided, WHERE `status` = input\_status.
        *   IF `reported_after` is provided, AND `status` is provided, add AND `reported_at` >= input\_reported\_after to the WHERE clause.
        *   IF `resolved_before` is provided, AND `status` is provided, add AND `resolved_at` <= input\_resolved\_before to the WHERE clause.
    3.  Return the resulting list of maintenance records.

**4. update\_maintenance\_record**
*   **Input Parameters:** id (Maintenance Record ID), issue\_description (Optional), status (Optional), resolved\_at (Optional), technician\_id (Optional), notes (Optional)
*   **Logic:**
    1.  Check if the maintenance record with the given ID exists. IF NOT, return Error.
    2.  UPDATE the `maintenance_records` table, setting the specified fields to the new values.
    3.  Set `updated_at` to the current time.
    4.  Ensure that status transitions follow workflow rules (e.g., preventing transition from 'In Progress' to 'Completed' without an intervening 'Testing/Verification' state).
    5.  Return success status.

**5. delete\_maintenance\_record**
*   **Input Parameters:** id (Maintenance Record ID)
*   **Logic:**
    1.  Check if the maintenance record with the given ID exists. IF NOT, return Error.
    2.  DELETE the record from the `maintenance_records` table where `id` equals the input ID.
    3.  Return success status.