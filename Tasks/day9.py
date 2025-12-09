import requests


parameters = {"job_run_type": "Eventbased", "job_def_type": "Derived", "call_sid": call.sid,
              "application_name": request.json['application_name'],
              "job_run_date": date_part_start, "tenant_id": 'NA', "job_run_status": 'Success',
              "job_run_start_time": date_part_start,
              "job_run_end_time": date_part_end}

api = 'https://crmcomm-b-jj5z5v7fva-uk.a.run.app/job_run_create'
response = requests.post(api, json=parameters)
response_data = response.json()