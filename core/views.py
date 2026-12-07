from django.shortcuts import render
import requests
import time 
import random
import json
from django.http import JsonResponse
from django.shortcuts import render
from .models import Player

from .models import Player,Team

# admin section (to add functionality later)

def register(request):
    return render(request,'register.html')

def login(request):
    return render(request,'login.html')

def profile(request):
    return render(request,'profile.html')

def logout(request):
    return render(request,'logout.html')


def about(request):
    return render(request,'about.html')

def faq(request):
    return render(request,'faq.html')