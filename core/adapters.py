from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from metrics.models import Profile


class FootySocialAccountAdapter(DefaultSocialAccountAdapter):

    def save_user(self, request, sociallogin, form=None):
        user = super().save_user(
            request,
            sociallogin,
            form=form
        )

        Profile.objects.get_or_create(user=user)

        return user