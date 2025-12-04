from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status
from .models import Subscriber
from .serializers import SubscriberSerializer
from .utils import send_confirmation_email


# Create your views here.



class SubscribeView(generics.ListCreateAPIView):
    queryset = Subscriber.objects.all()
    serializer_class = SubscriberSerializer

    def create(self, request, *args, **kwargs):
        email = request.data.get("email")

        if not email:
            return Response({"detail": "Email is required."}, status=status.HTTP_400_BAD_REQUEST)

        if Subscriber.objects.filter(email=email).exists():
            return Response({"detail": "This email is already subscribed."}, status=status.HTTP_400_BAD_REQUEST)

        serializer = self.get_serializer(data={"email": email})
        serializer.is_valid(raise_exception=True)
        subscriber = serializer.save()

        # Send confirmation email
        send_confirmation_email(email)

        return Response(
            {
                "success": True,
                "detail": f" {email} subscribed successfully! Confirmation email sent."
            },
            status=status.HTTP_201_CREATED,
)