from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class GroupRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    allowed_groups = ()
    raise_exception = True

    def test_func(self):
        return self.request.user.groups.filter(name__in=self.allowed_groups).exists()
