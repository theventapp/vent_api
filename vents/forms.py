from django import forms
from .models import Vent, Comment

class VentForm(forms.ModelForm):
    class Meta:
        model = Vent
        fields = ['text', 'image']

class CommentForm(forms.ModelForm):
    parent_comment = forms.ModelChoiceField(queryset=Comment.objects.all(), required=False, empty_label=None)

    class Meta:
        model = Comment
        fields = ['text', 'parent_comment']

    def __init__(self, *args, **kwargs):
        vent = kwargs.pop('vent', None)
        super(CommentForm, self).__init__(*args, **kwargs)
        if vent:
            self.fields['parent_comment'].queryset = Comment.objects.filter(vent=vent)