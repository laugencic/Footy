from django.db import models

# Create your models here.
class Team(models.Model):
    name        = models.CharField(max_length=100)
    crest       = models.URLField(max_length=500, blank=True)   # URL can be long
    team_id     = models.CharField(max_length=20, unique=True)
    founded_year= models.CharField(max_length=4, blank=True)    # API returns a string like "1932"
    stadium     = models.CharField(max_length=200, blank=True)
    country     = models.CharField(max_length=100, blank=True)
    nickname    = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.name} ({self.team_id})"
    
class Player(models.Model):
    name=models.CharField(max_length=100)
    photo=models.URLField(blank=True,null=True)
    player_id=models.CharField(max_length=20,unique=True)
    nationality=models.CharField(max_length=20)
    teams_played=models.ManyToManyField(Team,related_name='former_teams')
    # milestones=models.ManyToManyField(blank=True,null=True,related_name='player_milestones')

    def __str__(self):
        return f"{self.name} details"

