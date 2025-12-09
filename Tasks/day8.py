import requests
from flask import Flask, request, jsonify
def internalApiCalling():
    url = "http://localhost:5000/customers"
    response = requests.get(url)

    if response.status_code == 200:
        print("Data from internal API:", response.json())
    else:
        print("Failed:", response.status_code)

internalApiCalling()

