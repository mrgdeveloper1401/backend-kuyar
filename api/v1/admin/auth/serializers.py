from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.serializers import ModelSerializer

from apps.auth_app.models import User, UserAddress, UserVerify


class UserSerializer(ModelSerializer):
    class Meta:
        model = User
        exclude = ("user_permissions", "groups", "password", "is_deleted", "deleted_at")
        read_only_fields = ("last_login", "is_superuser", "date_joined")


class UserAddressSerializer(ModelSerializer):
    class Meta:
        model = UserAddress
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("user_id",)

    def create(self, validated_data):
        user_id = self.context["user_id"]

        if not User.objects.filter(id=user_id).exists():
            raise NotFound(detail="User not found")

        return UserAddress.objects.create(user_id=user_id, **validated_data)


class UserVerifySerializer(ModelSerializer):
    class Meta:
        model = UserVerify
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("user",)

    def create(self, validated_data):
        user_id = int(self.context["user_id"])

        # check user
        if not User.objects.filter(id=user_id).exists():
            raise NotFound(detail="User not found")

        # check nation_code for prevent create duplicated
        if UserVerify.objects.filter(
            nation_code=validated_data["nation_code"]
        ).exists():
            raise ValidationError(detail="nation code already exists")

        return UserVerify.objects.create(user_id=user_id, **validated_data)
