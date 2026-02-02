from .models import UserProfile


def user_profile(request):
    """
    Context processor to make user_profile available in all templates.
    Returns None if user is not authenticated.
    """
    if request.user.is_authenticated:
        user_profile, created = UserProfile.objects.get_or_create(
            user=request.user,
            defaults={'role': 'admin'}
        )
        return {'user_profile': user_profile}
    return {'user_profile': None}
