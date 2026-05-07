import os
import sys


def get_db_config():
    return {
        "host": os.getenv("CI_DB_HOST", "10.14.0.210"),
        "user": os.getenv("CI_DB_USER", "web_user"),
        "password": os.getenv("CI_DB_PASSWORD", ""),
        "database": os.getenv("CI_DB_NAME", "purplle_purplle2"),
    }


ZONE_INSERT_SQL = """
INSERT INTO shipping_zone (
    label,
    carrier_id,
    warehouse_id,
    cod_fixed_cost,
    cod_cost_percentage,
    cod_type,
    rvp_fixed_cost,
    rto_factor,
    active,
    created_by,
    created_on
) VALUES
    (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""


SHIPPING_ZONE_ROWS = [
    ("Local", 2, 0.0, 1.0, "flat", 0.0, 0.0, 1, 1740, 1605094852),
    ("Regional", 2, 10.0, 1.0, "flat", 1.0, 1.0, 1, 755, 1559047255),
]


SHIPPING_COST_ROWS = [
    ("fixed", 10.0, 0.0, 500.0, 500, None, None, None, None, 2, "1", 10.0, 0.0, 0, 1),
    ("variable", 10.0, 500.0, 1000.0, 500, None, None, None, None, 2, "1", 10.0, 0.0, 0, 1),
    ("variable", 10.0, 1000.0, 10000.0, 500, None, None, None, None, 2, "1", 10.0, 0.0, 0, 1),
]


COD_AREA_ROW = (1, 24, 1692622200, 2, "1", 0, "green_zone", 1)


PREPAID_AREA_ROW = (1, 24, 1710164336, 2, "1", 0, "green_zone", 1, 0)


def get_connection():
    db_config = get_db_config()
    if not db_config["password"]:
        raise RuntimeError(
            "Missing CI_DB_PASSWORD environment variable. "
            "Set it before running this tool."
        )

    try:
        import mysql.connector

        connection = mysql.connector.connect(**db_config)
        return connection, "mysql.connector"
    except ImportError:
        try:
            import pymysql

            connection = pymysql.connect(
                host=db_config["host"],
                user=db_config["user"],
                password=db_config["password"],
                database=db_config["database"],
                autocommit=False,
            )
            return connection, "pymysql"
        except ImportError:
            print(
                "Missing database driver. Install one of these packages:\n"
                "  pip install mysql-connector-python\n"
                "or\n"
                "  pip install pymysql"
            )
            sys.exit(1)


def get_integer_input(prompt):
    user_input = input(prompt).strip()
    if not user_input.isdigit():
        print("Value must be a whole number.")
        sys.exit(1)
    return int(user_input)


def print_project_intro():
    print("\n================================")
    print("Data Creation for New CI")
    print("================================\n")
    print("This script creates shipping setup data for a new CI configuration.")
    print("It will ask for two values before updating the database:\n")
    print("1. carrier_id")
    print("   Enter the carrier ID for which the new shipping zones should be created.")
    print("   Example: 123\n")
    print("2. area_id")
    print("   Enter the area ID where the new Local and Regional zone setup should apply.")
    print("   Example: 456\n")
    print("Important:")
    print("- Both inputs must be whole numbers.")
    print("- Existing COD and prepaid area mappings for the entered area_id will be deactivated.")
    print("- New Local and Regional shipping zones, costs, COD area, and prepaid area records will be created.")
    print("- If any database step fails, all changes will be rolled back.\n")


def create_shipping_zone_setup(carrier_id, area_id):
    connection, driver = get_connection()
    cursor = connection.cursor()

    zone_ids = []

    try:
        cursor.execute(
            "UPDATE shipping_codarea SET is_active = 0 WHERE area_id = %s",
            (area_id,),
        )
        deactivated_codarea = cursor.rowcount

        cursor.execute(
            "UPDATE shipping_prepaidarea SET is_active = 0 WHERE area_id = %s",
            (area_id,),
        )
        deactivated_prepaidarea = cursor.rowcount

        for row in SHIPPING_ZONE_ROWS:
            zone_values = (
                row[0],
                carrier_id,
                row[1],
                row[2],
                row[3],
                row[4],
                row[5],
                row[6],
                row[7],
                row[8],
                row[9],
            )
            cursor.execute(ZONE_INSERT_SQL, zone_values)
            zone_ids.append(cursor.lastrowid)

        shipping_cost_values = []
        for zone_id in zone_ids:
            for row in SHIPPING_COST_ROWS:
                shipping_cost_values.append(
                    (
                        area_id,
                        zone_id,
                        carrier_id,
                        row[0],
                        row[1],
                        row[2],
                        row[3],
                        row[4],
                        row[5],
                        row[6],
                        row[7],
                        row[8],
                        row[9],
                        row[10],
                        row[11],
                        row[12],
                        row[13],
                        row[14],
                    )
                )

        cursor.executemany(
            """
            INSERT INTO shipping_cost (
                area_id,
                zone_id,
                carrier_id,
                cost_type,
                cost,
                weight_lower_limit,
                weight_upper_limit,
                multiple,
                cost_upto_500,
                cost_above_500,
                cod_price,
                cod_percent_price,
                warehouse_id,
                priority,
                rvp_fixed_cost,
                rto_factor,
                is_rto,
                is_active
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            )
            """,
            shipping_cost_values,
        )

        cod_area_values = []
        prepaid_area_values = []
        for zone_id in zone_ids:
            cod_area_values.append(
                (
                    area_id,
                    zone_id,
                    carrier_id,
                    COD_AREA_ROW[0],
                    COD_AREA_ROW[1],
                    COD_AREA_ROW[2],
                    COD_AREA_ROW[3],
                    COD_AREA_ROW[4],
                    COD_AREA_ROW[5],
                    COD_AREA_ROW[6],
                    COD_AREA_ROW[7],
                )
            )
            prepaid_area_values.append(
                (
                    area_id,
                    zone_id,
                    carrier_id,
                    PREPAID_AREA_ROW[0],
                    PREPAID_AREA_ROW[1],
                    PREPAID_AREA_ROW[2],
                    PREPAID_AREA_ROW[3],
                    PREPAID_AREA_ROW[4],
                    PREPAID_AREA_ROW[5],
                    PREPAID_AREA_ROW[6],
                    PREPAID_AREA_ROW[7],
                    PREPAID_AREA_ROW[8],
                )
            )

        cursor.executemany(
            """
            INSERT INTO shipping_codarea (
                area_id,
                zone_id,
                carrier_id,
                is_active,
                expected_delivery_hours,
                time_stamp,
                warehouse_id,
                priority,
                cod_buffer,
                area_label,
                is_manual
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            )
            """,
            cod_area_values,
        )

        cursor.executemany(
            """
            INSERT INTO shipping_prepaidarea (
                area_id,
                zone_id,
                carrier_id,
                is_active,
                expected_delivery_hours,
                time_stamp,
                warehouse_id,
                priority,
                prepaid_buffer,
                area_label,
                is_updated,
                is_manual
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            )
            """,
            prepaid_area_values,
        )

        cursor.executemany(
            """
            UPDATE shipping_codarea
            SET is_active = 1
            WHERE area_id = %s AND zone_id = %s AND carrier_id = %s
            """,
            [(area_id, zone_id, carrier_id) for zone_id in zone_ids],
        )

        cursor.executemany(
            """
            UPDATE shipping_prepaidarea
            SET is_active = 1
            WHERE area_id = %s AND zone_id = %s AND carrier_id = %s
            """,
            [(area_id, zone_id, carrier_id) for zone_id in zone_ids],
        )

        result = {
            "area_id": area_id,
            "carrier_id": carrier_id,
            "driver": driver,
            "zone_ids": zone_ids,
            "shipping_zone_rows": len(zone_ids),
            "shipping_cost_rows": len(shipping_cost_values),
            "shipping_codarea_rows": len(cod_area_values),
            "shipping_prepaidarea_rows": len(prepaid_area_values),
            "deactivated_codarea_rows": deactivated_codarea,
            "deactivated_prepaidarea_rows": deactivated_prepaidarea,
        }
        connection.commit()
        return result
    except Exception as exc:
        connection.rollback()
        raise RuntimeError(f"Insert failed: {exc}") from exc
    finally:
        cursor.close()
        connection.close()


def print_result(result):
    print("\nInsert completed successfully.")
    print(f"Zone IDs created: {result['zone_ids']}")
    print("\nEntries created in tables:")
    print(f"- shipping_zone: {result['shipping_zone_rows']} rows")
    print(f"- shipping_cost: {result['shipping_cost_rows']} rows")
    print(f"- shipping_codarea: {result['shipping_codarea_rows']} rows")
    print(f"- shipping_prepaidarea: {result['shipping_prepaidarea_rows']} rows")
    print("\nActivation updates:")
    print(
        f"- shipping_codarea deactivated for area_id {result['area_id']}: "
        f"{result['deactivated_codarea_rows']} rows"
    )
    print(
        f"- shipping_prepaidarea deactivated for area_id {result['area_id']}: "
        f"{result['deactivated_prepaidarea_rows']} rows"
    )
    print(
        f"- Active combinations kept for area_id={result['area_id']}, "
        f"carrier_id={result['carrier_id']}, zone_ids={result['zone_ids']}"
    )
    print(
        f"\nInputs used: area_id={result['area_id']}, "
        f"carrier_id={result['carrier_id']}, driver={result['driver']}"
    )


def main():
    print_project_intro()
    carrier_id = get_integer_input("Enter carrier_id for the new CI setup: ")
    area_id = get_integer_input("Enter area_id where this CI setup should be applied: ")
    try:
        result = create_shipping_zone_setup(carrier_id, area_id)
    except Exception as exc:
        print(exc)
        sys.exit(1)
    print_result(result)


if __name__ == "__main__":
    main()
