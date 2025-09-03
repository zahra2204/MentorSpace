from django.shortcuts import render, redirect, get_object_or_404
# from ..models import Status
# from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from ..forms import MenteeRegisterForm, UserUpdateForm, ProfileUpdateForm, UserInfoForm
from django.views.generic import TemplateView

from django.contrib.auth import get_user_model

from ..models import Msg, Conversation, Reply

User = get_user_model()
from django.http import HttpResponseRedirect
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponseRedirect, HttpResponse
from django.urls import reverse

from django.views.generic import (View, TemplateView,
                                  ListView, DetailView,
                                  CreateView, UpdateView,
                                  DeleteView)

from django.urls import reverse_lazy
from .. import models
from django.contrib.messages.views import SuccessMessageMixin

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.mixins import UserPassesTestMixin

from ..forms import SendForm
from django.db.models import Count, Q
from ..render import Render

from django.contrib.auth import get_user_model
User = get_user_model()
def home(request):
    """Home landing page"""
    return render(request, 'home.html')


# """Home account landing page after you login"""
# @login_required
# def account(request):

# users = User.objects.all().filter(is_mentor=True)

# context = {

# 'users': users


# }

# return render(request, 'menti/account.html', context)


class AccountList(LoginRequiredMixin, UserPassesTestMixin, View):

    def test_func(self):
        return self.request.user.is_mentee

    """
    List all of the Users that we want.
    """

    def get(self, request):
        users = User.objects.all().filter(is_mentor=True)

        context = {
            'users': users,

        }

        return render(request, "menti/account.html", context)


def register(request):
    """Controls the register module"""

    registered = False

    if request.method == 'POST':

        form1 = MenteeRegisterForm(request.POST)
        form2 = UserInfoForm(request.POST)

        if form1.is_valid() and form2.is_valid():
            user = form1.save()
            user.is_mentee = True
            user.save()

            info = form2.save(commit=False)
            info.user = user
            info.save()

            registered = True

            messages.success(request, f'Your account has been created! You are now able to log in')

            return redirect('login')

    else:

        form1 = MenteeRegisterForm()
        form2 = UserInfoForm()

    return render(request, 'menti/register.html', {'form1': form1, 'form2': form2, })


# class MenteeSignUpView(CreateView):
# model = User
# form_class = MenteeRegisterForm
# template_name = 'menti/register.html'

# def get_context_data(self, **kwargs):
# kwargs['user_type'] = 'mentee'
# return super().get_context_data(**kwargs)

# def form_valid(self, form):
# user = form.save()
# login(self.request, user)
# return redirect('login')


def user_login(request):
    """Login function"""

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(username=username, password=password)
        if user:
            if user.is_active:
                login(request, user)
                messages.success(request, f'Welcome To your Account')
                return HttpResponseRedirect(reverse('account'))

            else:
                return HttpResponse("Your account was inactive.")
        else:
            print("Someone tried to login and failed.")
            print("They used username: {} and password: {}".format(username, password))
            return HttpResponse("Invalid login details given")
    else:
        return render(request, 'menti/login.html', {})


@login_required
def profile(request):
    """View, Update Your Profile"""

    if not request.user.is_mentee:
        return redirect('home')

    if request.method == 'POST':

        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)

        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, f'Your account has been Updated!')
            return redirect('profile')

    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)

    context = {

        'u_form': u_form,
        'p_form': p_form
    }

    return render(request, 'menti/profile.html', context)


class MessageCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    """Creates new message"""

    fields = ('receipient', 'msg_content')
    model = Msg
    template_name = 'menti/messagecreate.html'

    def test_func(self):
        return self.request.user.is_mentee

    def form_valid(self, form):
        form.instance.sender = self.request.user

        return super().form_valid(form)

    def get_success_url(self):
        return reverse('list')


class MessageListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """Views lists of messages you have sent to other users"""

    model = Conversation
    template_name = 'menti/listmessages.html'
    context_object_name = 'conversation1'
    paginate_by = 2

    def test_func(self):
        return self.request.user.is_mentee

    def get_queryset(self):
        return self.model.objects.filter(sender=self.request.user)


class SentDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    """details the message sent"""

    model = Msg
    context_object_name = 'messo'
    template_name = 'menti/sent.html'

    def test_func(self):
        return self.request.user.is_mentee

    def get_queryset(self):
        return self.model.objects.filter(sender=self.request.user)


class InboxView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """Views lists of inbox messages received"""

    model = Msg
    context_object_name = 'inbox'
    template_name = 'menti/inbox.html'

    def test_func(self):
        return self.request.user.is_mentee

    def get_queryset(self):
        return self.model.objects.filter(receipient=self.request.user)


class InboxDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    """Inbox Detailed view"""

    model = Msg
    context_object_name = 'messo'
    template_name = 'menti/inboxview.html'

    def test_func(self):
        return self.request.user.is_mentee

    def get_queryset(self):
        return self.model.objects.filter(receipient=self.request.user)


class MessageView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    """controls messege view"""

    template_name = 'menti/messages-module.html'

    def test_func(self):
        return self.request.user.is_mentee

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['count'] = Msg.objects.filter(receipient=self.request.user).filter(is_approved=False).count()
        context['count1'] = Msg.objects.filter(sender=self.request.user).filter(is_approved=True).count()
        context['count3'] = Conversation.objects.filter(receipient=self.request.user).count()
        context['count4'] = Conversation.objects.filter(sender=self.request.user).count()

        return context

    def get_queryset(self):
        return self.model.objects.filter(receipient=self.request.user)


def messege_view(request):
    """Views the Message Module"""

    if not request.user.is_mentee:
        return redirect('home')

    return render(request, 'menti/messages-module.html', )


class SentMessageDelete(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Deletes Sent Messages"""

    model = models.Msg
    success_url = reverse_lazy("list")
    template_name = 'menti/sentmessage_delete.html'

    def test_func(self):
        return self.request.user.is_mentee


class Approved(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """view list of approved messages from mentors"""

    def test_func(self):
        return self.request.user.is_mentee

    # def get(self, request):

    # messo = Msg.objects.filter(is_approved=True).order_by('-date_approved')

    # context = {

    # 'messo': messo,

    # }

    # return render(request, "menti/approved.html", context)

    model = Msg.objects.filter(is_approved=True).order_by('-date_approved')

    template_name = 'menti/approved.html'

    context_object_name = 'messo'

    paginate_by = 5

    def get_queryset(self):
        return self.model.filter(sender=self.request.user)


class Pdf(View):
    """Pdf of Approved Requests"""

    def get(self, request):
        messo1 = Msg.objects.filter(is_approved=True).order_by('-date_approved').filter(sender=self.request.user)

        params = {
            'messo1': messo1,

            'request': request
        }
        return Render.render('menti/pdf.html', params)


class CreateMessageView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, CreateView):
    """create new message for a specific user from the profile"""

    fields = ('msg_content',)
    model = Msg
    template_name = 'menti/sendindividual.html'
    success_message = 'Your Message has Been Sent!'

    def test_func(self):
        return self.request.user.is_mentee

    def form_valid(self, form):
        form.instance.sender = self.request.user
        form.instance.receipient = User.objects.get(pk=self.kwargs['pk'])

        return super().form_valid(form)

    def get_success_url(self):
        return reverse('list')


class ProfileDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    """view details of a user in the profile"""

    model = User
    context_object_name = 'user'
    template_name = 'menti/profile_detail.html'

    def test_func(self):
        return self.request.user.is_mentee


class ConversationListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """List all chat conversation by a user"""

    model = Conversation
    template_name = 'menti/list-converations.html'
    context_object_name = 'conversation'
    paginate_by = 5

    def test_func(self):
        return self.request.user.is_mentee

    def get_queryset(self):
        return self.model.objects.filter(receipient=self.request.user)


class ConversationDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    """List Conversations"""

    model = Conversation
    template_name = 'menti/conversation1.html'
    context_object_name = 'conv'

    def test_func(self):
        return self.request.user.is_mentee

    def get_queryset(self):
        return self.model.objects.filter(receipient=self.request.user)


class ConversationList1View(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    """List Conversation"""

    model = Conversation
    template_name = 'menti/conversation2.html'
    context_object_name = 'conversation'

    def test_func(self):
        return self.request.user.is_mentee

    def get_queryset(self):
        return self.model.objects.filter(receipient=self.request.user)


def con(request, pk):
    """List conversations"""

    conv = get_object_or_404(Conversation, pk=pk)

    context = {

        'conv': conv,

    }

    return render(request, 'menti/conversation1.html', context)


class ReplyCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    """Replies by a user"""

    fields = ('reply',)
    model = Reply
    template_name = 'menti/conversation.html'

    def test_func(self):
        return self.request.user.is_mentee

    def form_valid(self, form):
        form.instance.sender = self.request.user
        form.instance.conversation = Conversation.objects.get(pk=self.kwargs['pk'])
        return super().form_valid(form)

    def get_success_url(self):
        conversation = self.object.conversation
        return reverse_lazy('conv1-reply', kwargs={'pk': self.object.conversation_id})

    def get_queryset(self):
        return self.model.objects.filter(receipient=self.request.user)


class ConversationDeleteView(DeleteView):
    """delete view Chat"""
    model = Reply
    template_name = 'menti/chat-confirm-delete.html'

    # success_url = reverse_lazy('conv1')

    def get_success_url(self):
        conversation = self.object.conversation
        return reverse_lazy('conv1-reply', kwargs={'pk': self.object.conversation_id})


def search(request):
    """Search For Users"""

    if not request.user.is_mentee:
        return redirect('home')

    queryset = User.objects.all()

    query = request.GET.get('q')

    if query:
        queryset = queryset.filter(

            Q(username__icontains=query) |
            Q(first_name__icontains=query)

        ).distinct()

    context = {

        'queryset': queryset
    }

    return render(request, 'menti/search_results.html', context)


class CreateIndividualMessageView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, CreateView):
    """create new message for a specific user from search query"""

    fields = ('conversation',)
    model = Conversation
    template_name = 'menti/messagecreate2.html'
    success_message = 'Your Conversation Has been Created!'

    def test_func(self):
        return self.request.user.is_mentee

    def form_valid(self, form):
        form.instance.sender = self.request.user
        form.instance.receipient = User.objects.get(pk=self.kwargs['pk'])

        return super().form_valid(form)

    def get_success_url(self):
        return reverse('list')


class Profile2DetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    """view details of a user search in the profile"""

    model = User
    context_object_name = 'user'
    template_name = 'menti/profile_detail1.html'

    def test_func(self):
        return self.request.user.is_mentee


class Reply1CreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    """Replies by a user"""

    fields = ('reply',)
    model = Reply
    template_name = 'menti/conversation3.html'

    def test_func(self):
        return self.request.user.is_mentee

    def form_valid(self, form):
        form.instance.sender = self.request.user
        form.instance.conversation = Conversation.objects.get(pk=self.kwargs['pk'])
        return super().form_valid(form)

    def get_success_url(self):
        conversation = self.object.conversation
        return reverse_lazy('conv3-reply', kwargs={'pk': self.object.conversation_id})

    def get_queryset(self):
        return self.model.objects.filter(receipient=self.request.user)


def con1(request, pk):
    """View individual conversation"""

    conv = get_object_or_404(Conversation, pk=pk)

    context = {

        'conv': conv,

    }

    return render(request, 'menti/conversation4.html', context)



from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
# mentee/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect


# your_app/views/mentee.py



from django.shortcuts import render, get_object_or_404, redirect
from ..models import Mentor, Mentee, Meeting
from ..forms import MeetingForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib import messages
from django.template.loader import render_to_string
from django.core.mail import EmailMultiAlternatives
from django.conf import settings



from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings



from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings



from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string


@login_required
def schedule_meeting_view(request, pk):
    user = get_object_or_404(User, pk=pk)
    mentor = get_object_or_404(Mentor, user=user)
    mentee = get_object_or_404(Mentee, user=request.user)

    if request.method == 'POST':
        form = MeetingForm(request.POST)
        if form.is_valid():
            meeting = form.save(commit=False)
            meeting.mentor = mentor
            meeting.mentee = mentee
            meeting.save()

            # Generate meeting room link
            meeting_url = request.build_absolute_uri(f'/meeting-room/{meeting.id}/')

            # Email context
            context = {
                'mentor_name': mentor.user.first_name or mentor.user.username,
                'mentee_name': mentee.user.first_name or mentee.user.username,
                'mentee_email': mentee.user.email,
                'meeting_date': meeting.appointment_date.strftime('%Y-%m-%d'),
                'meeting_time': meeting.time_slot.strftime('%H:%M'),
                'meeting_url': meeting_url,
            }

            subject = f"New Meeting Scheduled with {context['mentee_name']}"
            from_email = settings.EMAIL_HOST_USER  # fixed sender (apsit112204@gmail.com)
            to_email = [mentor.user.email]  # mentor is the recipient

            html_content = render_to_string('menti/meeting_invite.html', context)

            email = EmailMultiAlternatives(subject, '', from_email, to_email)
            email.attach_alternative(html_content, "text/html")

            # 🔑 this makes sure when mentor hits "Reply", the response goes to the mentee
            email.extra_headers = {'Reply-To': mentee.user.email}

            # Debugging - confirm before sending
            print("FROM:", from_email)
            print("TO:", to_email)

            email.send()

            messages.success(request, "Meeting scheduled and email sent to the mentor.")
            return redirect('account')
    else:
        form = MeetingForm()

    return render(request, 'menti/schedule_meeting.html', {'mentor': mentor, 'form': form})
