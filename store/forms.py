from django import forms
from .models import ReviewRating
# from category.models import Category

class ReviewForm(forms.ModelForm):
    # subject = forms.CharField(max_length=100)
    # review = forms.CharField(widget=forms.Textarea, max_length=2000)

    class Meta:
        model = ReviewRating
        fields = ['subject', 'review', 'rating']