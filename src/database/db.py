
from src.database.config import supabase, supabase_admin
from datetime import datetime, timezone
import bcrypt



def hash_pass(pwd):
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()

def check_pass(pwd, hashed):
    return bcrypt.checkpw(pwd.encode(), hashed.encode())


def check_teacher_exists(username):
    # Check for unique username, returns false when username is already taken
    response = supabase.table("teachers").select("username").eq("username", username).execute()
    return len(response.data) > 0 



def create_teacher(username, password, name):

    data = { "username" : username, "password": hash_pass(password), "name": name}
    response = supabase.table("teachers").insert(data).execute()
    return response.data



def teacher_login(username, password):
    response = supabase.table("teachers").select("*").eq("username", username).execute()
    if response.data:
        teacher = response.data[0]
        if check_pass(password, teacher['password']):
            return teacher
    return None


def get_all_students():
    response = supabase.table('students').select("*").execute()
    return response.data

def create_student(new_name, face_embedding=None, voice_embedding=None):
    data = {'name': new_name, 'face_embedding':face_embedding, "voice_embedding": voice_embedding}
    response = supabase.table('students').insert(data).execute()
    return response.data



def create_subject(subject_code, name, section, teacher_id):
    data = {"subject_code": subject_code, "name": name, "section": section, "teacher_id": teacher_id}
    response = supabase.table("subjects").insert(data).execute()
    return response.data

def get_teacher_subjects(teacher_id):
    response = supabase.table('subjects').select("*, subject_students(count), attendance_logs(timestamp)").eq("teacher_id", teacher_id).execute()
    subjects = response.data


    for sub in subjects:
        sub['total_students'] = sub.get("subject_students", [{}])[0].get('count', 0) if sub.get('subject_students') else 0
        attendance = sub.get('attendance_logs', [])
        unique_sessions = len(set(log['timestamp'] for log in attendance))
        sub['total_classes'] = unique_sessions


        sub.pop('subject_student', None)
        sub.pop('attendance_logs', None)

    return subjects


def  enroll_student_to_subject(student_id, subject_id):
    data = {'student_id': student_id, "subject_id": subject_id}
    response= supabase.table('subject_students').insert(data).execute()
    return response.data



def  unenroll_student_to_subject(student_id, subject_id):
    response= supabase.table('subject_students').delete().eq('student_id', student_id).eq('subject_id', subject_id).execute()
    return response.data



def get_student_subjects(student_id):
    response = supabase.table('subject_students').select('*, subjects(*)').eq('student_id', student_id).execute()
    return response.data


def get_student_attendance(student_id):
    response = supabase.table('attendance_logs').select('*, subjects(*)').eq('student_id', student_id).execute()
    return response.data



def create_attendance(logs, teacher_id):

    if not logs:
        raise ValueError("No attendance records to save!")

    if isinstance(logs, dict):
        logs = [logs]

    if not isinstance(logs, list):
        raise ValueError("Attendance logs must be a list.")

    clean_logs = []

    for log in logs:

        student_id = log.get("student_id")
        subject_id = log.get("subject_id")

        if student_id is None or subject_id is None:
            raise ValueError(
                "student_id and subject_id are required."
            )

        if "is_present" not in log:
            raise ValueError("Missing is_present field.")

        # Verify teacher owns this subject
        subject = (
            supabase_admin
            .table("subjects")
            .select("subject_id")
            .eq("subject_id", subject_id)
            .eq("teacher_id", teacher_id)
            .execute()
        )

        if not subject.data:
            raise PermissionError(
                f"You are not authorized for subject {subject_id}"
            )

        # Prepare only valid database columns
        attendance_record = {
            "student_id": student_id,
            "subject_id": subject_id,
            "is_present": bool(log["is_present"]),
            "timestamp": log.get("timestamp") or
                datetime.now(timezone.utc).isoformat()
        }

        clean_logs.append(attendance_record)

    # Insert attendance
    response = (
        supabase_admin
        .table("attendance_logs")
        .insert(clean_logs)
        .execute()
    )

    print("Attendance saved:", response.data)

    return response.data




def get_attendance_for_teacher(teacher_id):

    response = (
        supabase_admin
        .table("attendance_logs")
        .select("*, subjects!inner(*)")
        .eq("subjects.teacher_id", teacher_id)
        .order("timestamp", desc=True)
        .execute()
    )

    return response.data
