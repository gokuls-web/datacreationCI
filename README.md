# Data Creation for New CI

This project contains a web dashboard and a Python utility for creating shipping zone data for a new CI setup.

## File Overview

### `app.py`

This is the Flask web dashboard. Team members can open it in a browser, enter `carrier_id` and `area_id`, confirm the database update, and create the new CI shipping setup.

### `insert_shipping_zone.py`

This script creates new shipping zone setup records for a selected `carrier_id` and `area_id`.

When you run it, the script:

1. Prompts for a `carrier_id`.
2. Prompts for an `area_id`.
3. Connects to the database configured in `DB_CONFIG`.
4. Deactivates existing COD and prepaid area mappings for the given `area_id`.
5. Inserts two new records into `shipping_zone`:
   - `Local`
   - `Regional`
6. Uses the newly created zone IDs to insert shipping cost slabs into `shipping_cost`.
7. Inserts matching COD area records into `shipping_codarea`.
8. Inserts matching prepaid area records into `shipping_prepaidarea`.
9. Reactivates the newly inserted COD and prepaid mappings for the selected `area_id`, `carrier_id`, and generated zone IDs.
10. Commits all changes if everything succeeds.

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

## Required Python Packages

Install the required packages with:

```bash
pip install -r requirements.txt
```

The project uses:

- `Flask` for the HTML dashboard.
- `mysql-connector-python` for connecting to MySQL.

## Database Configuration

Before running the terminal script or dashboard, set these environment variables:

```text
CI_DB_HOST=10.14.0.210
CI_DB_USER=web_user
CI_DB_PASSWORD=your_database_password
CI_DB_NAME=purplle_purplle2
```

Use `.env.example` as a reference. Do not commit a real `.env` file or database password to Git.

In PowerShell, you can set the password for the current terminal session like this:

```powershell
$env:CI_DB_PASSWORD="your_database_password"
```

If the host, user, and database name are the same as the defaults, only `CI_DB_PASSWORD` is required.

## How To Run The Dashboard

Open a terminal in this project folder:

```text
C:\Users\gokul\OneDrive\Desktop\CI data automation
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Set the database password:

```powershell
$env:CI_DB_PASSWORD="your_database_password"
```

Start the dashboard:

```bash
python app.py
```

Open this URL in the browser:

```text
http://127.0.0.1:5000
```

## How To Use The Dashboard

The dashboard shows the project name:

```text
Data Creation for New CI
```

Then it asks for:

### 1. Carrier ID

Enter the carrier ID for which the new shipping zone setup should be created.

Example:

```text
123
```

### 2. Area ID

Enter the area ID where the Local and Regional zone setup should be applied.

Example:

```text
456
```

### 3. Confirm Database Update

Tick the confirmation checkbox. This is required because the dashboard will update live database tables.

Then click:

```text
Create CI Data
```

After completion, the dashboard displays:

- New zone IDs created.
- Number of rows inserted into each table.
- Number of old COD/prepaid area rows deactivated.
- Database driver used.

## How To Run From Terminal

Open a terminal in this project folder:

```text
C:\Users\gokul\OneDrive\Desktop\CI data automation
```

Then run the script:

```bash
python insert_shipping_zone.py
```

The script will ask for two inputs in the terminal.

### 1. Enter `carrier_id`

First, the script asks:

```text
Enter carrier_id:
```

Type the carrier ID for which the new CI shipping zone data needs to be created, then press `Enter`.

Example:

```text
Enter carrier_id: 123
```

The value must be a whole number. If you enter text, decimals, or leave it blank, the script stops with this message:

```text
Value must be a whole number.
```

### 2. Enter `area_id`

Next, the script asks:

```text
Enter area_id:
```

Type the area ID where the new CI shipping zone setup should be applied, then press `Enter`.

Example:

```text
Enter area_id: 456
```

This value also must be a whole number.

## What Happens After Giving Input

After both terminal inputs are provided, the script starts the database operation.

For the entered `area_id`, it first deactivates the existing active records in:

- `shipping_codarea`
- `shipping_prepaidarea`

Then, for the entered `carrier_id`, it creates two new shipping zones:

- `Local`
- `Regional`

After creating those zones, the script uses the generated zone IDs to create related records in:

- `shipping_cost`
- `shipping_codarea`
- `shipping_prepaidarea`

Finally, it activates the newly inserted COD and prepaid records for the selected `area_id`, `carrier_id`, and generated zone IDs.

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

- The script only accepts whole numbers for `carrier_id` and `area_id`.
- All database changes are made in a single transaction.
- Existing COD and prepaid mappings for the selected `area_id` are deactivated before the new mappings are inserted and activated.
- Database password should be provided through `CI_DB_PASSWORD`, not written directly in code.
- `.env` is ignored by Git so local secrets are not published.

## Publishing To Git

Before publishing, confirm that no real database password is present in the project files.

Recommended Git commands from this project folder:

```bash
git init
git add .
git commit -m "Add CI data creation dashboard"
git branch -M main
git remote add origin <your-git-repository-url>
git push -u origin main
```

Replace `<your-git-repository-url>` with your team's Git repository URL.
