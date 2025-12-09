from flask import Flask, request, jsonify
from flask_restful import Api, Resource
import psycopg2
import smtplib
from email.mime.text import MIMEText 
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler  
from app_config import SMTP_EMAIL, SMTP_PASSWORD
import uuid
import re
