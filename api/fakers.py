from .models import *
from faker import Faker
fake = Faker()
import random

def generate_random_data(n=10):
    student_list = []
    for _ in range(0, n):
        student_list.append({
            'name': fake.name(),
            'age': random.randint(18, 40),
            'address': fake.address(),
            'father_name': fake.name()}
        ) 
    return student_list