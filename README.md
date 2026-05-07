# Data Creation for New CI

This project is a terminal-only Python utility for creating shipping zone data for a new CI setup.

## Main File

### `insert_shipping_zone.py`

This script creates new shipping zone setup records for a selected `carrier_id` and `area_id`.

When you run it, the script:

1. Shows the project name and explains what input is required.
2. Prompts for a `carrier_id`.
3. Prompts for an `area_id`.
4. Connects to the configured MySQL database.
5. Deactivates existing COD and prepaid area mappings for the given `area_id`.
6. Inserts two new records into `shipping_zone`:
   - `Local`
   - `Regional`
7. Uses the newly created zone IDs to insert shipping cost slabs into `shipping_cost`.
8. Inserts matching COD area records into `shipping_codarea`.
9. Inserts matching prepaid area records into `shipping_prepaidarea`.
10. Reactivates the newly inserted COD and prepaid mappings for the selected `area_id`, `carrier_id`, and generated zone IDs.
11. Commits all changes if everything succeeds.

If any step fails, the script rolls back the full transaction so partial data is not left in the database.

## Database Tables Updated

The script writes to these tables:

- `shipping_zone`
- `shipping_cost`
- `shipping_codarea`
- `shipping_prepaidarea`

It also updates existing rows in:

- `shipping_codarea`
- `shipping_prepaidarea`

## Required Python Package

Install the required MySQL driver with:

```bash
pip install -r requirements.txt
```

The project uses:

- `mysql-connector-python` for connecting to MySQL.

## Database Configuration

The script uses these defaults unless you override them:

```text
CI_DB_HOST=10.14.0.210
CI_DB_USER=web_user
CI_DB_NAME=purplle_purplle2
```

When you run the script, it asks for the database password in the terminal:

```text
Enter database password:
```

You can still set the password through an environment variable if you do not want to type it each time:

```powershell
$env:CI_DB_PASSWORD="your_database_password"
```

You can also override the default host, user, and database name in PowerShell:

```powershell
$env:CI_DB_HOST="10.14.0.210"
$env:CI_DB_USER="web_user"
$env:CI_DB_NAME="purplle_purplle2"
```

Do not write the real database password directly in the code or commit it to Git.

## How To Run From Terminal

Open a terminal in this project folder:

```text
C:\Users\gokul\OneDrive\Desktop\CI data automation
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the script:

```bash
python insert_shipping_zone.py
```

The terminal first shows:

```text
Data Creation for New CI
```

Then it explains what the script will do before asking for input.

### 1. Enter `carrier_id`

First, the script asks:

```text
Enter carrier_id for the new CI setup:
```

Type the carrier ID for which the new CI shipping zone data needs to be created, then press `Enter`.

Example:

```text
Enter carrier_id for the new CI setup: 123
```

The value must be a whole number. If you enter text, decimals, or leave it blank, the script stops with this message:

```text
Value must be a whole number.
```

### 2. Enter `area_id`

Next, the script asks:

```text
Enter area_id where this CI setup should be applied:
```

Type the area ID where the new CI shipping zone setup should be applied, then press `Enter`.

Example:

```text
Enter area_id where this CI setup should be applied: 456
```

This value also must be a whole number.

### 3. Enter Database Password

After the input values are accepted, the script asks:

```text
Enter database password:
```

Type the database password and press `Enter`.

## Successful Run Output

After a successful run, the terminal prints:

- The new zone IDs created.
- How many rows were inserted into each table.
- How many previous COD/prepaid area rows were deactivated.
- The final input values and database driver used.

Example output format:

```text
Insert completed successfully.
Zone IDs created: [101, 102]

Entries created in tables:
- shipping_zone: 2 rows
- shipping_cost: 6 rows
- shipping_codarea: 2 rows
- shipping_prepaidarea: 2 rows

Activation updates:
- shipping_codarea deactivated for area_id 456: 3 rows
- shipping_prepaidarea deactivated for area_id 456: 3 rows
- Active combinations kept for area_id=456, carrier_id=123, zone_ids=[101, 102]

Inputs used: area_id=456, carrier_id=123, driver=mysql.connector
```

## Important Notes

- This project is terminal-only now. It does not include an HTML dashboard.
- The script only accepts whole numbers for `carrier_id` and `area_id`.
- All database changes are made in a single transaction.
- Existing COD and prepaid mappings for the selected `area_id` are deactivated before the new mappings are inserted and activated.
- Database password is requested in the terminal if `CI_DB_PASSWORD` is not already set.
