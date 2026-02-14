from django import forms
from .models import Question, Answer, UserQuestionAnswer

class QuizTakeForm(forms.Form):
    def __init__(self, question, *args, **kwargs):
        super(QuizTakeForm, self).__init__(*args, **kwargs)
        # We can handle one question per page or all questions.
        # Let's support all questions on one page for now, as it's simpler to replicate "Tutor LMS" single page quiz style first.
        # Wait, if `question` argument is passed, it implies single question?
        # Let's change init to accept a quiz or list of questions.
        pass

class QuizAllQuestionsForm(forms.Form):
    def __init__(self, quiz, *args, **kwargs):
        super(QuizAllQuestionsForm, self).__init__(*args, **kwargs)
        questions = quiz.questions.all().order_by('order')
        for question in questions:
            field_name = f"question_{question.id}"
            choices = []
            for answer in question.answers.all():
                choices.append((answer.id, answer.text))
            
            # Use RadioSelect for single choice
            if question.question_type == 'single':
                self.fields[field_name] = forms.ChoiceField(
                    label=question.text,
                    required=True,
                    choices=choices,
                    widget=forms.RadioSelect
                )
            elif question.question_type == 'multiple':
                self.fields[field_name] = forms.MultipleChoiceField(
                    label=question.text,
                    required=True,
                    choices=choices,
                    widget=forms.CheckboxSelectMultiple
                )
