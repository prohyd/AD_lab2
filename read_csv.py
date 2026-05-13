import csv
import os
from dotenv import load_dotenv

load_dotenv()

path = os.getenv("ABSOLUT_PATH")

def read_csv(newline = ' ', encoding = 'utf-8'):
    with open(path, newline = '', encoding = 'utf-8') as csvfile:
        reader = csv.reader(csvfile)
        next(reader)
        for row in csvfile:
            yield row