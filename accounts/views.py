from django.contrib.auth import get_user_model
from rest_framework import viewsets, permissions
from rest_framework.decorators import action, permission_classes
from rest_framework.response import Response
from django.core.mail import send_mail
from django.urls import reverse
from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from .models import Profile
from .serializers import UserSerializer, ProfileSerializer, PasswordResetSerializer
from vents.models import Vent
from vents.serializers import OwnVentSerializer
from rest_framework.permissions import IsAuthenticated
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

User = get_user_model()

@method_decorator(csrf_exempt, name='dispatch')
class UserViewSet(viewsets.ModelViewSet):
    queryset = get_user_model().objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    @action(detail=False, methods=['get', 'put'], permission_classes=[IsAuthenticated])
    @csrf_exempt
    def profile(self, request):
        profile, created = Profile.objects.get_or_create(user=request.user)
        if request.method == 'GET':
            serializer = ProfileSerializer(profile)
            print("Serializer data:", serializer.data)
            return Response(serializer.data)
        elif request.method == 'PUT':
            serializer = ProfileSerializer(profile, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=400)

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def my_vents(self, request):
        vents = Vent.objects.filter(user=request.user)
        serializer = OwnVentSerializer(vents, many=True, context={'request': request})
        
        vent_data = serializer.data
        for vent, data in zip(vents, vent_data):
            data['total_avocs'] = vent.total_avocs
        return Response(vent_data)

    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def forgot_password(self, request):
        username = request.data.get('username')
        try:
            user = User.objects.get(username=username)
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            reset_url = request.build_absolute_uri(
                reverse('reset-password', kwargs={'uidb64': uid, 'token': token})
            )
            send_mail(
                'Password Reset',
                f'Click this link to reset your password: {reset_url}',
                settings.DEFAULT_FROM_EMAIL,
                ['osmantfenfaquee@example.com'],  
                fail_silently=True, 
            )
            return Response({"message": "Password reset link sent."})
        except User.DoesNotExist:
            return Response({"error": "Invalid username."}, status=404)

    @action(detail=False, methods=['post'], url_path='reset-password/(?P<uidb64>[^/.]+)/(?P<token>[^/.]+)', permission_classes=[permissions.AllowAny])
    def reset_password(self, request, uidb64, token):
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
            if not default_token_generator.check_token(user, token):
                return Response({"error": "Invalid or expired reset token."}, status=400)

            serializer = PasswordResetSerializer(data=request.data, user=user)
            if serializer.is_valid():
                serializer.save()
                user.update_verification_badge()
                return Response({"message": "Password reset successfully."})
            else:
                return Response(serializer.errors, status=400)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response({"error": "Invalid reset link."}, status=400)


    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def check_verification_badge(self, request):
        user = request.user
        badge_status = user.update_verification_badge()
        return Response({"is_verified_badge": badge_status})
    