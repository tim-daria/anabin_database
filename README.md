# anabin_database
Tool for automatically extracting university and institution data and degrees data from the anabin database

## Usage

This tool consists of two main scripts:

1.  `anabin_universities.py`: For extracting university and institution data.
2.  `anabin_degrees.py`: For extracting degree data.

### Prerequisites

*   Python 3.6 or higher
*   The following Python packages:
    *   `requests`
    *   `sqlite3`
    *   `tqdm`

You can install these packages using pip:

```bash
pip install requests tqdm
```

### Running the Scripts

1.  **Extract University and Institution Data:**

    Navigate to the directory containing the scripts in your terminal.

    Run the `anabin_universities.py` script:

    ```bash
    python anabin_universities.py
    ```

    This script will extract university and institution data from the Anabin database and store it in a SQLite database file (default name: `anabin.db`).

2.  **Extract Degree Data:**

    After successfully running the university script, run the `anabin_degrees.py` script:

    ```bash
    python anabin_degrees.py
    ```

    This script will extract degree data from the Anabin database and store it in the same SQLite database file.

### Database

The data is stored in a SQLite database file named `anabin.db` (or whatever you have configured as `DB_NAME`). You can use any SQLite browser to view and query the data.

### Configuration

*   **`DB_NAME`:**  The database filename can be changed by modifying the `DB_NAME` variable at the beginning of each script.
*   **`LIMIT`:** The number of results fetched per API request can be adjusted by changing the `LIMIT` variable.
