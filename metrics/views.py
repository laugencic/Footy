from django.shortcuts import render,redirect
from .models import Profile
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from core.models import Player,Team
import random


# these will be where the user interactions are handled 

def home(request):
    return render(request,'home.html')

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username').strip()
        password = request.POST.get('password').strip()
        email    = request.POST.get('email')

        if not (username and password and email):
            return render(request, 'register.html', {'error': 'All fields required'})

        if User.objects.filter(username=username).exists():
            return render(request, 'register.html', {'error': 'Username taken'})
        
        if User.objects.filter(email=email).exists():
            return render(request, 'register.html', {'error': 'Email already registered.'})

        user = User.objects.create_user(username=username, password=password, email=email)
        Profile.objects.create(user=user)   # if you keep a separate Profile model
        return redirect('profile')

    return render(request, 'register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not username or not password:
            messages.error(request, 'Username and password are required.')
            return render(request, 'login.html')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('profile')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html')

@login_required
def profile(request):
    profile=request.user.profile
    return render(request,'profile.html',{'profile':profile})

def logout(request):
    return render(request,'logout.html')



import re

def players(request):

    all_players = list(Player.objects.all())

    if not all_players:
        return render(request, "players.html", {"player": None})

    player = None
    error = None
    success = None

    if request.method == "POST":

        action = request.POST.get("action")
        submitted_player_id = request.POST.get("player_id_submitted")

        if action == "submit":

            answer = request.POST.get("player_answer", "").strip()

            try:
                player = Player.objects.get(
                    player_id=submitted_player_id
                )

                # Extract individual words from both names
                answer_tokens = set(
                    re.findall(r"[^\W_]+", answer.casefold())
                )

                player_tokens = set(
                    re.findall(r"[^\W_]+", player.name.casefold())
                )

                # Every word entered must exist in the official name
                if answer_tokens and answer_tokens.issubset(player_tokens):
                    success = "Correct! Well done."
                else:
                    error = "Incorrect answer. Try again or move on."

            except (Player.DoesNotExist, ValueError, TypeError):
                player = random.choice(all_players)
                error = "We couldn't identify that player. Please try again."

        else:
            player = random.choice(all_players)
            error = "Something went wrong. Please try again."

    else:
        # GET request: select a new player
        excluded_id = request.GET.get("exclude")

        remaining_players = [
            p for p in all_players
            if str(p.player_id) != str(excluded_id)
        ]

        player = random.choice(remaining_players or all_players)

    return render(
        request,
        "players.html",
        {
            "player": player,
            "error": error,
            "success": success,
        }
    )




def normalise(value):
    """Remove spaces, punctuation and capitalisation differences."""
    return re.sub(r"[^\w]", "", str(value)).casefold()


def teams(request):

    all_teams = list(Team.objects.all())

    if not all_teams:
        return render(request, "teams.html", {"team": None})

    team = None
    feedback = []
    success = None
    error = None

    if request.method == "POST":

        submitted_team_id = request.POST.get("team_id_submitted")

        try:
            team = Team.objects.get(team_id=submitted_team_id)

        except (Team.DoesNotExist, ValueError, TypeError):
            team = random.choice(all_teams)
            error = "We couldn't identify this club. Please try again."

        if team and not error:

            answers = {
                "Club name": request.POST.get("team_name", "").strip(),
                "Home stadium": request.POST.get("stadium", "").strip(),
                "Country": request.POST.get("country", "").strip(),
                "Year founded": request.POST.get("year_formed", "").strip(),
            }

            correct_count = 0
            answered_count = 0

            # Check the club name separately to allow partial names
            for label, answer in answers.items():

                if not answer:
                    feedback.append({
                        "label": label,
                        "message": "Not answered",
                        "correct": False
                    })
                    continue

                answered_count += 1

                if label == "Club name":

                    answer_words = set(
                        re.findall(r"[^\W_]+", answer.casefold())
                    )

                    team_words = set(
                        re.findall(r"[^\W_]+", team.name.casefold())
                    )

                    is_correct = bool(
                        answer_words and answer_words.issubset(team_words)
                    )

                else:

                    official_value = getattr(
                        team,
                        {
                            "Home stadium": "stadium",
                            "Country": "country",
                            "Year founded": "year_formed",
                        }[label],
                        None
                    )

                    if official_value is None:
                        feedback.append({
                            "label": label,
                            "message": "Official information unavailable",
                            "correct": False
                        })
                        continue

                    is_correct = (
                        normalise(answer) == normalise(official_value)
                    )

                if is_correct:
                    correct_count += 1

                    feedback.append({
                        "label": label,
                        "message": "Correct!",
                        "correct": True
                    })

                else:
                    feedback.append({
                        "label": label,
                        "message": "Incorrect",
                        "correct": False
                    })

            if correct_count == 4:
                success = "Excellent! You got all four answers correct."

            elif correct_count > 0:
                error = f"You got {correct_count} out of 4 answers correct. Keep going!"

            else:
                error = "None of your answers were correct. Better luck next time!"

    else:

        # GET request: choose a new club
        excluded_id = request.GET.get("exclude")

        remaining_teams = [
            t for t in all_teams
            if str(t.team_id) != str(excluded_id)
        ]

        team = random.choice(remaining_teams or all_teams)

    return render(
        request,
        "teams.html",
        {
            "team": team,
            "feedback": feedback,
            "success": success,
            "error": error,
        }
    )
