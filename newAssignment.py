import mysql.connector
import json
import os

def run_professional_sync(folder_path):
    # --- 1. Database Connection ---
    conn_params = {
        "host": "mariadb.vamk.fi",
        "user": "e2501622",
        "password": "v4ThxpsrpDz",
        "database": "e2501622_database",
        "port": 3306
    }

    try:
        db = mysql.connector.connect(**conn_params)
        cursor = db.cursor()
        db.autocommit = False  # Ensure proper transaction handling

        # --- 2. Loop Through All JSON Files ---
        # This finds every file in the folder ending in .json
        files = [f for f in os.listdir(folder_path) if f.endswith('.json')]
        
        if not files:
            print("No JSON files found in the directory.")
            return

        for filename in files:
            print(f"\n--- Processing File: {filename} ---")
            
            # Extract code (e.g., '091-010-0669-0001')
            p_code = filename.replace('.json', '')

            # --- 3. Check if Property Exists ---
            cursor.execute("SELECT id, name FROM property WHERE code = %s", (p_code,))
            result = cursor.fetchone()

            if result:
                prop_id = result[0]
                print(f"Property {p_code} exists (Name: {result[1]}). ID: {prop_id}")
            else:
                # --- 4. If missing, ask for Info (The 'Enter New Data' requirement) ---
                print(f"Property {p_code} is NOT in the database.")
                p_name = input(f"Enter Name for property {p_code}: ")
                p_loc = input(f"Enter Location for property {p_code}: ")

                cursor.execute("INSERT INTO property (code, name, location) VALUES (%s, %s, %s)", 
                               (p_code, p_name, p_loc))
                db.commit()
                cursor.fetchall()  # Consume any remaining results
                prop_id = cursor.lastrowid
                print(f"Created property with internal ID: {prop_id}")

            # --- 5. Insert Electricity Data ---
            file_full_path = os.path.join(folder_path, filename)
            try:
                with open(file_full_path, 'r') as f:
                    data = json.load(f)

                readings = []
                
                # Handle both array of readings and single reading object
                if isinstance(data, list):
                    items_to_process = data
                elif isinstance(data, dict):
                    if 'readings' in data and isinstance(data['readings'], list):
                        items_to_process = data['readings']
                    else:
                        # Single reading object
                        items_to_process = [data]
                else:
                    print(f"Warning: {filename} has unexpected data format. Skipping.")
                    continue

                # Process each reading
                for idx, item in enumerate(items_to_process):
                    if not isinstance(item, dict):
                        print(f"Warning: Item {idx} in {filename} is not a dict. Skipping.")
                        continue
                    if 'timestamp' not in item or 'value' not in item:
                        print(f"Warning: Item {idx} in {filename} missing 'timestamp' or 'value'. Skipping this item.")
                        continue
                    readings.append((prop_id, item['timestamp'], item['value']))

                if readings:
                    cursor.executemany(
                        "INSERT INTO electricity (property, timestamp, value) VALUES (%s, %s, %s)",
                        readings
                    )
                    db.commit()
                    cursor.fetchall()  # Consume any remaining results
                    print(f"Successfully added {len(readings)} readings.")
                else:
                    print(f"No valid readings found in {filename}.")

            except json.JSONDecodeError as je:
                print(f"Error: {filename} is not valid JSON: {je}")
            except Exception as fe:
                print(f"Error processing {filename}: {fe}")

        # --- 6. THE FINAL GROUP BY ---
        # Now that the loop is done, we summarize EVERYTHING.
        print("\n" + "="*50)
        print("FINAL DATABASE SUMMARY (GROUP BY)")
        print("="*50)
        
        summary_query = """
            SELECT p.code, p.name, SUM(e.value) as total_kwh, COUNT(e.id) as total_readings
            FROM property p
            LEFT JOIN electricity e ON p.id = e.property
            GROUP BY p.id, p.code, p.name
            ORDER BY total_kwh DESC
        """
        cursor.execute(summary_query)
        report = cursor.fetchall()

        if report:
            print(f"{'CODE':<20} {'NAME':<20} {'TOTAL kWh':<12} {'COUNT'}")
            print("-" * 65)
            for row in report:
                total_kwh = row[2] if row[2] is not None else 0
                count = row[3] if row[3] is not None else 0
                print(f"{row[0]:<20} {row[1]:<20} {total_kwh:<12.2f} {count}")
        else:
            print("No properties or readings found in the database.")

    except mysql.connector.Error as err:
        print(f"Database Error: {err}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'db' in locals() and db.is_connected():
            cursor.close()
            db.close()

# Start the program. Just put your folder path here (e.g., './data')
if __name__ == "__main__":
    run_professional_sync("./")