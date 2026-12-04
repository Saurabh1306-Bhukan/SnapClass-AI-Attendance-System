# import streamlit as st
# from src.database.db import enroll_student_to_subject
# from src.database.config import supabase

# import time


# @st.dialog("Enroll in Subject")
# def enroll_dialog():
#     st.write('Enter the subject code provided by your teacher to enroll')
#     join_code = st.text_input('Subject Code', placeholder='Eg. CS101')

#     if st.button('Enroll now', type='primary', width='stretch'):
#         if join_code:
#             res = supabase.table('subjects').select('subject_id, name, subject_code').eq('subject_code', join_code).execute()
#             if res.data:
#                 subject = res.data[0]
#                 student_id = st.session_state.student_data['student_id']

#                 check = supabase.table('subject_students').select('*').eq('subject_id', subject['subject_id']).eq('student_id', student_id).execute()
#                 if check.data:
#                     st.warning('You are already enrolled in this program')
#                 else:
#                     enroll_student_to_subject(student_id, subject['subject_id'])
#                     st.success('Succesfully enrolled!')
#                     time.sleep(1)
#                     st.rerun()
#         else:
#             st.warning('Please enter a subject code')




import streamlit as st
import time

from src.database.db import enroll_student_to_subject
from src.database.config import supabase


@st.dialog("Enroll in Subject")
def enroll_dialog():

    st.write(
        "Enter the subject code provided by your teacher to enroll."
    )

    join_code = st.text_input(
        "Subject Code",
        placeholder="Eg. CS101"
    )

    if st.button("Enroll now", type="primary", width="stretch"):

        if not join_code.strip():
            st.warning("Please enter a subject code.")
            return

        try:
            # Get student ID
            if "student_data" not in st.session_state:
                st.error("Student session not found. Please log in again.")
                return

            student_id = st.session_state.student_data["student_id"]

            # Find subject
            res = (
                supabase.table("subjects")
                .select("subject_id, name, subject_code")
                .eq("subject_code", join_code.strip())
                .execute()
            )

            if not res.data:
                st.error("Invalid subject code. Please check and try again.")
                return

            subject = res.data[0]
            subject_id = subject["subject_id"]

            # Check existing enrollment
            check = (
                supabase.table("subject_students")
                .select("student_id")
                .eq("subject_id", subject_id)
                .eq("student_id", student_id)
                .execute()
            )

            if check.data:
                st.warning("You are already enrolled in this subject.")
                return

            # Enroll student
            enroll_student_to_subject(
                student_id,
                subject_id
            )

            st.success(
                f"Successfully enrolled in {subject['name']}!"
            )

            time.sleep(1)
            st.rerun()

        except Exception as e:
            st.error(f"Enrollment failed: {str(e)}")
            print("Enrollment Error:", repr(e))
