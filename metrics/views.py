from django.shortcuts import render,redirect
from .models import Profile
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login,logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
import random
import re
from .forms import ProfileForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction, IntegrityError
from core.scoring import award_points, calculate_player_points
from core.models import FootballPlayer, FootballClub, ScoreEvent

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



@login_required
def players(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    error = None
    success = None
    points_awarded = 0
    player = None

    answered_ids = set(
        ScoreEvent.objects.filter(
            profile=profile,
            mode="players",
            reference_id__startswith="tm:"
        ).values_list("reference_id", flat=True)
    )

    answered_ids = {
        reference_id.replace("tm:", "", 1)
        for reference_id in answered_ids
    }

    if request.method == "POST":
        action = request.POST.get("action")
        submitted_player_id = request.POST.get("player_id_submitted")

        if action == "submit":
            answer = request.POST.get("player_answer", "").strip()

            try:
                player = FootballPlayer.objects.get(
                    transfermarkt_id=submitted_player_id
                )

                points = calculate_player_points(answer, player.name)

                if points > 0:
                    result = award_points(
                        user=request.user,
                        mode="players",
                        reference_id=f"tm:{player.transfermarkt_id}",
                        submitted_answer=answer,
                        points=points,
                    )

                    points_awarded = result["points_awarded"]

                    if result["already_played"]:
                        success = "You've already earned points for this player."
                    else:
                        success = f"Correct! You earned {points_awarded} points."

                else:
                    error = "Incorrect answer. Try again or move on."

            except (FootballPlayer.DoesNotExist, ValueError, TypeError):
                error = "We couldn't identify that player. Please try again."

        else:
            error = "Something went wrong. Please try again."

    else:
        excluded_id = request.GET.get("exclude")

        remaining_players = FootballPlayer.objects.exclude(
            transfermarkt_id__in=answered_ids
        )

        if excluded_id:
            remaining_players = remaining_players.exclude(
                transfermarkt_id=excluded_id
            )

        player = remaining_players.order_by("?").first()

    return render(
        request,
        "players.html",
        {
            "player": player,
            "error": error,
            "success": success,
            "points_awarded": points_awarded,
            "profile": profile,
        }
    )

def normalise(value):
    """Remove spaces, punctuation and capitalisation differences."""
    return re.sub(r"[^\w]", "", str(value)).casefold()



@login_required
def teams(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    team = None
    feedback = []
    success = None
    error = None
    points_awarded = 0

    answered_ids = set(
        ScoreEvent.objects.filter(
            profile=profile,
            mode="teams",
            reference_id__startswith="tm:"
        ).values_list("reference_id", flat=True)
    )

    answered_ids = {
        reference_id.replace("tm:", "", 1)
        for reference_id in answered_ids
    }

    if request.method == "POST":
        submitted_team_id = request.POST.get("team_id_submitted")

        try:
            team = FootballClub.objects.get(
                transfermarkt_id=submitted_team_id
            )

        except (FootballClub.DoesNotExist, ValueError, TypeError):
            error = "We couldn't identify this club. Please try again."

        if team and not error:

            answers = {
                "Club name": request.POST.get("team_name", "").strip(),
                "Home stadium": request.POST.get("stadium", "").strip(),
                "Country": request.POST.get("country", "").strip(),
            }

            field_points = {
                "Club name": 10,
                "Home stadium": 6,
                "Country": 4,
            }

            field_names = {
                "Club name": "name",
                "Home stadium": "stadium",
                "Country": "country",
            }

            correct_count = 0
            total_points = 0

            for label, answer in answers.items():

                if not answer:
                    feedback.append({
                        "label": label,
                        "message": "Not answered",
                        "correct": False
                    })
                    continue

                official_value = getattr(team, field_names[label], None)

                if not official_value or not str(official_value).strip():
                    feedback.append({
                        "label": label,
                        "message": "Official information unavailable",
                        "correct": False
                    })
                    continue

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
                    is_correct = (
                        normalise(answer) == normalise(official_value)
                    )

                if is_correct:
                    correct_count += 1
                    total_points += field_points[label]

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

            if total_points > 0:
                result = award_points(
                    user=request.user,
                    mode="teams",
                    reference_id=f"tm:{team.transfermarkt_id}",
                    submitted_answer=str(answers),
                    points=total_points,
                )

                points_awarded = result["points_awarded"]

                if result["already_played"]:
                    success = "You've already earned points for this club."
                elif correct_count == 3:
                    success = f"Excellent! You earned {points_awarded} points."
                else:
                    success = f"You earned {points_awarded} points."

            else:
                error = "None of your answers were correct. Better luck next time!"

    else:
        excluded_id = request.GET.get("exclude")

        remaining_teams = FootballClub.objects.exclude(
            transfermarkt_id__in=answered_ids
        )

        if excluded_id:
            remaining_teams = remaining_teams.exclude(
                transfermarkt_id=excluded_id
            )

        team = remaining_teams.order_by("?").first()

    return render(
        request,
        "teams.html",
        {
            "team": team,
            "feedback": feedback,
            "success": success,
            "error": error,
            "points_awarded": points_awarded,
            "profile": profile,
        }
    )
