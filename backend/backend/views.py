from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from rest_framework import status
from rest_framework_simplejwt.authentication import JWTAuthentication

from conversations.models import *
from doctors.models import *
from hospitals.models import *
from ai_agent.agent import *
from ai_agent.tools import *
from ai_agent.prompts import *
from ai_agent.services import *
from ai_agent.schemas import *
from conversations.serializers import *
from safety.rules import *


class CurrentUser(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "id": request.user.id,
            "username": request.user.username,
            "email": request.user.email,
        })


def check_required_data():
    return {
        "doctors": Doctor.objects.exists(),
        "hospitals": Hospital.objects.exists(),
    }


class PostUser(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")

        if not email:
            return Response(
                {"detail": "Email is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not password:
            return Response(
                {"detail": "Password is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        username = request.data.get("username") or email.split("@")[0]

        if User.objects.filter(email=email).exists():
            return Response(
                {"detail": "A user with this email already exists."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if User.objects.filter(username=username).exists():
            return Response(
                {"detail": "A user with this username already exists."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
        )

        return Response(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
            },
            status=status.HTTP_201_CREATED,
        )


class PosteChate(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        data = request.data
        message_text = data.get("message")

        if not message_text:
            return Response(
                {"detail": "Message is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        conversation_id = data.get("conversation")
        conversation = None

        if conversation_id:
            try:
                conversation = Conversation.objects.get(id=conversation_id, sender=request.user)
            except Conversation.DoesNotExist:
                return Response(
                    {"detail": "Conversation not found."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            if conversation.sender_id != request.user.id:
                return Response(
                    {"detail": "You do not have access to this conversation."},
                    status=status.HTTP_403_FORBIDDEN,
                )
        else:
            required = check_required_data()

            if not required["doctors"]:
                return Response(
                    {"detail": "No doctors available."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if not required["hospitals"]:
                return Response(
                    {"detail": "No hospitals available."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            conversation = Conversation.objects.create(sender=request.user)

        language = data.get("language", "")

        conversationserializer = ConversationSerializer(conversation)
        assessment = conversation.assessments.first() if conversation.assessments.exists() else None
        assessment_data = assessment.assessment_data if assessment else None

        assessments_required = REQUIRED_FIELDS
        assessments_optional = OPTIONAL_FIELDS

        message = Message.objects.create(
            conversation=conversation,
            content=message_text,
        )

        try:
            emergency_required = False

            if assessment_data:
                symptoms = assessment_data.get("symptoms")
                emergency_required = has_red_flags(symptoms)

            response_data = run_agent(
                message_text,
                language,
                conversationserializer.data,
                assessment_data,
                assessments_required,
                assessments_optional,
                emergency_required=emergency_required,
                validation=assessment.validation if assessment else False,
            )

            if not response_data or not response_data.get("message"):
                return Response(
                    {"detail": "The agent returned an invalid response."},
                    status=status.HTTP_502_BAD_GATEWAY,
                )

            new_assessment = response_data.get("assessment_data") or response_data.get("assessment")
            if new_assessment:
                if assessment:
                    assessment.assessment_data = new_assessment
                    assessment.emergency_required = emergency_required
                    assessment.validation = response_data.get("validation", False)
                    assessment.save()
                else:
                    PatientAssessment.objects.create(
                        conversation=conversation,
                        assessment_data=new_assessment,
                        emergency_required=emergency_required,
                        validation=response_data.get("validation", False),
                    )

            ResponseMessage.objects.create(
                message=message,
                content=response_data.get("message"),
            )

            return Response(
                {
                    "conversation": conversation.id,
                    "message": response_data.get("message"),
                },
                status=status.HTTP_200_OK,
            )

        except AgentError as e:
            logger.warning("AgentError in PosteChate: code=%s detail=%s", e.code, e.detail)
            return Response({"detail": e.detail}, status=e.code)

        except Exception as e:
            logger.exception("Unexpected error in PosteChate")
            return Response(
                {"detail": "An internal error occurred while processing your message."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )