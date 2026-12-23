from django.shortcuts import render,redirect
from .models import Profile
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login,logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from core.models import Player,Team
import random
import re
from .forms import ProfileForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction, IntegrityError



# these will be where the user interactions are handled 

def home(request):
    return render(request,'home.html')


def register(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        # 1. Check that all fields have been provided
        if not all([username, email, password, confirm_password]):
            return render(request, 'register.html', {
                'error': 'All fields are required.'
            })

        # 2. Check whether the username already exists
        if User.objects.filter(username__iexact=username).exists():
            return render(request, 'register.html', {
                'error': 'Username already taken.'
            })

        # 3. Check whether the email already exists
        if User.objects.filter(email__iexact=email).exists():
            return render(request, 'register.html', {
                'error': 'Email already registered.'
            })

        # 4. Confirm that both passwords match
        if password != confirm_password:
            return render(request, 'register.html', {
                'error': 'Your passwords do not match.'
            })

        # 5. Validate password strength using Django's validators
        try:
            validate_password(password)
        except ValidationError as error:
            return render(request, 'register.html', {
                'error': ' '.join(error.messages)
            })

        # 6. Create the user and their profile
        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password
                )

                Profile.objects.get_or_create(user=user)

        except IntegrityError:
            return render(request, 'register.html', {
                'error': 'Unable to create your account. Please try again.'
            })

        # 7. Redirect after successful registration
        return redirect('home')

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

    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')

    else:
        form = ProfileForm(instance=profile)

    # Ranking: number of users with strictly more points, plus one.
    ranking = Profile.objects.filter(
        points__gt=profile.points
    ).count() + 1

    context = {
        'profile': profile,
        'form': form,
        'ranking': ranking,
        'total_users': Profile.objects.count(),
        'points': profile.points,
    }

    return render(request, 'profile.html', context)


def logout_user(request):
    if request.method == "POST":
        logout(request)
        return redirect("home")
    return render(request, "logout.html")   # show the confirmation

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
