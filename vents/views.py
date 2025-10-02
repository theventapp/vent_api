from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Vent, Comment
from .serializers import VentSerializer, CommentSerializer

class VentViewSet(viewsets.ModelViewSet):
    queryset = Vent.objects.all()
    serializer_class = VentSerializer

    def get_permissions(self):
        return [permissions.AllowAny()] if self.action in ['list', 'retrieve'] else [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def like(self, request, pk=None):
        vent = self.get_object()
        (vent.remove_like(request.user) if vent.likes.filter(id=request.user.id).exists() else vent.add_like(request.user))
        return Response({'status': 'ok', 'likes_count': vent.likes.count(), 'avoc': vent.avoc, 'total_avocs': vent.total_avocs})

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def favorite(self, request, pk=None):
        vent = self.get_object()
        (vent.remove_favorite(request.user) if vent.favorites.filter(id=request.user.id).exists() else vent.add_favorite(request.user))
        return Response({'status': 'ok', 'favorites_count': vent.favorites.count(), 'is_favorited': vent.favorites.filter(id=request.user.id).exists(), 'avoc': vent.avoc, 'total_avocs': vent.total_avocs})

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def comment(self, request, pk=None):
        vent = self.get_object()
        if parent_id := request.data.get('parent_comment'):
            if not Comment.objects.filter(id=parent_id, vent=vent).exists():
                return Response({'error': 'Invalid parent comment'}, status=400)
        serializer = CommentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(vent=vent, user=request.user, parent_comment_id=parent_id)
            return Response({'status': 'ok', 'comment': serializer.data, 'comments_count': vent.comments.count(), 'avoc': vent.avoc, 'total_avocs': vent.total_avocs}, status=201)
        return Response(serializer.errors, status=400)

    @action(detail=True, methods=['delete'], permission_classes=[permissions.IsAuthenticated])
    def delete_comment(self, request, pk=None):
        vent = self.get_object()
        try:
            Comment.objects.get(id=request.data.get('comment_id'), vent=vent, user=request.user).delete()
            return Response({'status': 'ok', 'comments_count': vent.comments.count(), 'avoc': vent.avoc, 'total_avocs': vent.total_avocs})
        except Comment.DoesNotExist:
            return Response({'error': 'Comment not found or unauthorized'}, status=404)
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def like_comment(self, request, pk=None):
        vent = self.get_object()
        try:
            comment = Comment.objects.get(id=request.data.get('comment_id'), vent=vent)
        except Comment.DoesNotExist:
            return Response({'error': 'Comment not found'}, status=404)

        if comment.likes.filter(id=request.user.id).exists():
            comment.likes.remove(request.user)
        else:
            comment.likes.add(request.user)

        return Response({
            'status': 'ok',
            'likes_count': comment.likes.count(),
            'is_liked': comment.likes.filter(id=request.user.id).exists()
        })

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def reply_comment(self, request, pk=None):
        vent = self.get_object()
        parent_id = request.data.get('parent_comment')
        try:
            parent_comment = Comment.objects.get(id=parent_id, vent=vent)
        except Comment.DoesNotExist:
            return Response({'error': 'Parent comment not found'}, status=404)

        serializer = CommentSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save(vent=vent, user=request.user, parent_comment=parent_comment)
            return Response({'status': 'ok', 'reply': serializer.data}, status=201)
        return Response(serializer.errors, status=400)