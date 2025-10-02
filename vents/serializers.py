from rest_framework import serializers
from .models import Vent, Comment
from accounts.serializers import UserSerializer

class CommentSerializer(serializers.ModelSerializer):
    replies = serializers.SerializerMethodField()
    user = serializers.StringRelatedField(read_only=True)
    likes_count = serializers.IntegerField(source='likes.count', read_only=True)  
    is_liked = serializers.SerializerMethodField()


    class Meta:
        model = Comment
        fields = ['id', 'text', 'created_at', 'user', 'parent_comment', 'replies']

    def get_replies(self, obj):
        if obj.replies.exists():
            return CommentSerializer(obj.replies.all(), many=True).data
        return []
    
    def get_is_liked(self, obj):
        user = self.context['request'].user
        if user.is_authenticated:
            return obj.likes.filter(id=user.id).exists()
        return False


class VentSerializer(serializers.ModelSerializer):
    comments = CommentSerializer(many=True, read_only=True)
    likes_count = serializers.IntegerField(source='likes.count', read_only=True)
    favorites_count = serializers.IntegerField(source='favorites.count', read_only=True)
    is_favorited = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    avoc = serializers.IntegerField(source='total_avocs', read_only=True) 

    class Meta:
        model = Vent
        fields = ['id', 'text', 'image', 'video', 'created_at', 'likes_count', 'is_liked', 'favorites_count', 'is_favorited', 'comments', 'avoc']

    def get_is_liked(self, obj):
        user = self.context['request'].user
        if user.is_authenticated:
            return obj.likes.filter(id=user.id).exists()
        return False

    def get_is_favorited(self, obj):
        user = self.context['request'].user
        if user.is_authenticated:
            return obj.favorites.filter(id=user.id).exists()
        return False

    def get_avoc(self, obj):
        comment_count = obj.comments.count()
        if comment_count > 0:
            return obj.likes.count() / comment_count
        return 0  

class OwnVentSerializer(VentSerializer):
    user = UserSerializer(read_only=True)