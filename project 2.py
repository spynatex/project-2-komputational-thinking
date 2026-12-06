
room_database = {
    "R1": 4.0,
    "R2": 3.5
}


class_schedule = {
    "R1": [(480, 600), (630, 750)],  
    "R2": [(540, 660)]                
}

def time_to_minutes(time_str):
    """Mengubah format jam 'HH:MM' menjadi total menit."""
    hours, mins = map(int, time_str.split(":"))
    return hours * 60 + mins


def control_room_load(room_id, check_time, people, schedule, records):
    
    if room_id not in room_database:
        return "Invalid"
    
    rated_kw = room_database[room_id]
    current_min = time_to_minutes(check_time)
    
    
    if people > 0:
        status = "Active"
        used_kw = rated_kw             
    else:
       
        next_class_soon = False
        for start_min, end_min in schedule.get(room_id, []):
            time_until_class = start_min - current_min
            if 0 <= time_until_class <= 15:
                next_class_soon = True
                break
        
        if next_class_soon:
            status = "Eco Mode"
            used_kw = rated_kw * 0.5    
        else:
            status = "Cutoff"
            used_kw = 0.0               

    
    saved_kwh = rated_kw - used_kw
    records.append({
        "room": room_id,
        "time": check_time,
        "status": status,
        "used_kw": used_kw,
        "saved_kwh": saved_kwh
    })
    return status


daily_sensor_checks = [
    ("R1", "07:00", 0),    
    ("R1", "08:30", 25),   
    ("R99", "09:00", 0),   
    ("R1", "10:15", 0),    
    ("R1", "11:00", 30),   
    ("R2", "13:00", 0),    
    ("R1", "17:30", 0)     
]

records = []
rejected_logs = []

print("=== RUNNING SMART CLASSROOM LOAD SIMULATION ===\n")


for room_id, check_time, people in daily_sensor_checks:
    result = control_room_load(room_id, check_time, people, class_schedule, records)
    if result == "Invalid":
        rejected_logs.append((room_id, check_time))
print("1. ROOM LOAD STATUS LOG:")
print(f"{'Room':<6} | {'Time':<6} | {'Status':<10} | {'Used (kW)':<10} | {'Saved (kWh)':<11}")
print("-" * 55)
total_saved_kwh = 0.0
for r in records:
    print(f"{r['room']:<6} | {r['time']:<6} | {r['status']:<10} | {r['used_kw']:<10.1f} | {r['saved_kwh']:<11.1f}")
    total_saved_kwh += r['saved_kwh']

print("\n2. REJECTED / INVALID ROOM CHECKS:")
for room_id, check_time in rejected_logs:
    print(f"- Room {room_id} at {check_time} -> Rejected (Not in database)")

print(f"\n3. TOTAL ENERGY SAVED TODAY: {total_saved_kwh:.1f} kWh")

