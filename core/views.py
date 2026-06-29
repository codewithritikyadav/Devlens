from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import CodeReview, UserProfile
from .gemini import review_code
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import json
import os
import re
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash")

def home(request):
    return render(request, 'home.html')

def login_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password'})
    return render(request, 'login.html')


def register_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == "POST":
        full_name = request.POST.get("full_name")
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            return render(request, 'register.html', {'error': 'Passwords do not match'})
        if User.objects.filter(username=username).exists():
            return render(request, 'register.html', {'error': 'Username already taken'})
        if User.objects.filter(email=email).exists():
            return render(request, 'register.html', {'error': 'Email already registered'})

        user = User.objects.create_user(username=username, email=email, password=password)
        user.first_name = full_name
        user.save()
        UserProfile.objects.get_or_create(user=user)
        messages.success(request, 'Account created! Please login.')
        return redirect('login_page')
    return render(request, 'register.html')


def logout_page(request):
    logout(request)
    return redirect('home')


@login_required(login_url='/login/')
def dashboard(request):
    if request.method == "POST":
        code = request.POST.get("code")
        language = request.POST.get("language")
        ai_result = review_code(language, code)

        CodeReview.objects.create(
            user=request.user,
            code=code,
            language=language,
            ai_result=ai_result
        )
        request.session["ai_result"] = ai_result
        return redirect("dashboard")

    ai_result = request.session.pop("ai_result", None)
    sections = None

    if ai_result:
        sections = {
            "score": "",
            "errors": "",
            "improvements": "",
            "explanation": "",
            "final_code": "",
        }
        current_section = None
        for line in ai_result.splitlines():
            clean_line = line.strip().lower()
            if "score" in clean_line:
                current_section = "score"
                continue
            elif "error" in clean_line or "bug" in clean_line:
                current_section = "errors"
                continue
            elif "improvement" in clean_line or "best practice" in clean_line:
                current_section = "improvements"
                continue
            elif "line by line" in clean_line or "line-by-line" in clean_line:
                current_section = "explanation"
                continue
            elif "final" in clean_line and "code" in clean_line:
                current_section = "final_code"
                continue
            if current_section:
                sections[current_section] += line + "\n"

    return render(request, 'dashboard.html', {'sections': sections})


@login_required(login_url='/login/')
def history(request):
    reviews = CodeReview.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'history.html', {'reviews': reviews})


@login_required(login_url='/login/')
def profile(request):
    reviews = CodeReview.objects.filter(user=request.user)
    total = reviews.count()
    languages = reviews.values_list('language', flat=True)
    lang_count = {}
    for lang in languages:
        lang_count[lang] = lang_count.get(lang, 0) + 1
    top_language = max(lang_count, key=lang_count.get) if lang_count else "None"
    context = {
        'total_reviews': total,
        'top_language': top_language,
        'lang_count': lang_count,
        'recent_reviews': reviews[:5],
    }
    return render(request, 'profile.html', context)


def chatbot_page(request):
    return render(request, 'chatbot.html')


@csrf_exempt
def chatbot_api(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            user_message = data.get("message", "").strip()
            if not user_message:
                return JsonResponse({"reply": "Please enter a question."})

            prompt = f"""
You are DevLens AI Chatbot — a friendly coding mentor.
Help users with programming, debugging, and computer science concepts.
Rules:
- Do NOT use markdown symbols like **, ##, backticks, *, >
- Use plain text only
- Be clear, simple, and beginner-friendly
- For code questions, show corrected code clearly

User Question: {user_message}
"""
            response = model.generate_content(prompt)
            clean_reply = clean_ai_text(response.text)
            return JsonResponse({"reply": clean_reply})
        except Exception as e:
            return JsonResponse({"reply": f"Error: {str(e)}"})
    return JsonResponse({"reply": "Invalid request"}, status=400)


def clean_ai_text(text):
    if not text:
        return ""
    text = re.sub(r'```.*?```', '', text, flags=re.DOTALL)
    text = re.sub(r'[#*_`]+', '', text)
    text = re.sub(r'\n{2,}', '\n', text)
    return text.strip()