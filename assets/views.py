import csv
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.contrib import messages
from django.views.generic import ListView, TemplateView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db.models import Sum, Count, Q
from django.contrib.auth.mixins import LoginRequiredMixin

from .models import Asset, MaintenanceLog
from .forms import CustomCreationForm, MaintenanceLogForm
from .mixins import ManagerOrAdminRequiredMixin

# --- Export Logic ---
def export_assets_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="asset_report.csv"'
    writer = csv.writer(response)
    writer.writerow(['Asset Name', 'Type', 'Cost', 'Assigned User'])
    assets = Asset.objects.select_related('assigned_to').all()
    for asset in assets:
        user = asset.assigned_to.username if asset.assigned_to else "Unassigned"
        writer.writerow([asset.name, asset.get_asset_type_display(), asset.cost, user])
    return response

# --- Dashboard ---
class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "assets/dashboard.html"
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_asset_value'] = Asset.objects.aggregate(total=Sum('cost'))['total'] or 0
        context['assets_by_type'] = Asset.objects.values('asset_type').annotate(count=Count('id'))
        return context

# --- Asset List ---
class AssetListView(LoginRequiredMixin, ListView):
    model = Asset
    template_name = "assets/asset_list.html"
    context_object_name = "assets"
    paginate_by = 5 

    def get_queryset(self):
        queryset = Asset.objects.select_related('assigned_to').all()
        asset_type = self.request.GET.get('asset_type')
        search_query = self.request.GET.get('search')
        if asset_type: queryset = queryset.filter(asset_type=asset_type)
        if search_query:
            queryset = queryset.filter(Q(name__icontains=search_query) | Q(assigned_to__username__icontains=search_query))
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['asset_types'] = Asset.ASSET_TYPES
        return context

# --- Maintenance View (FIXED VARIABLE LOGS) ---
class MaintenanceCreateView(ManagerOrAdminRequiredMixin, CreateView):
    model = MaintenanceLog
    form_class = MaintenanceLogForm
    template_name = 'assets/asset_maintenance.html'
    success_url = reverse_lazy('asset-list')

    def form_valid(self, form):
        asset_obj = get_object_or_404(Asset, pk=self.kwargs['pk'])
        form.instance.asset = asset_obj
        messages.success(self.request, f"Maintenance record added for {asset_obj.name}.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        asset_obj = get_object_or_404(Asset, pk=self.kwargs['pk'])
        
        # Define 'maintenance_history' first
        maintenance_history = asset_obj.maintenance_logs.all().order_by('-service_date')
        
        context['asset'] = asset_obj
        context['maintenance_history'] = maintenance_history
        
        # Calculate sum using the defined variable 'maintenance_history'
        context['total_maintenance_cost'] = maintenance_history.aggregate(Sum('cost'))['cost__sum'] or 0
        return context

# --- Asset CRUD ---
class AssetCreateView(ManagerOrAdminRequiredMixin, CreateView):
    model = Asset
    template_name = "assets/asset_form.html"
    fields = ['name', 'asset_type', 'cost', 'assigned_to']
    success_url = reverse_lazy('asset-list')
    success_message = "Asset '%(name)s' was created successfully!"

class AssetUpdateView(ManagerOrAdminRequiredMixin, UpdateView):
    model = Asset
    template_name = 'assets/asset_form.html'
    fields = ['name', 'asset_type', 'cost', 'assigned_to']
    success_url = reverse_lazy('asset-list')
    success_message = "Asset '%(name)s' was updated successfully!"

class AssetDeleteView(ManagerOrAdminRequiredMixin, DeleteView):
    model = Asset
    template_name = 'assets/asset_confirm_delete.html'
    success_url = reverse_lazy('asset-list')
    success_message = "Asset '%(name)s' was deleted successfully!"

# --- History & Revert ---
class AssetHistoryView(LoginRequiredMixin, ListView):
    template_name = "assets/asset_history.html"
    context_object_name = "history_records"
    def get_queryset(self):
        asset = get_object_or_404(Asset, pk=self.kwargs['pk'])
        return asset.history.all()
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['asset'] = get_object_or_404(Asset, pk=self.kwargs['pk'])
        return context

class AssetRevertView(ManagerOrAdminRequiredMixin, View):
    def post(self, request, pk, history_id):
        asset = get_object_or_404(Asset, pk=pk)
        historical_record = get_object_or_404(asset.history.model, history_id=history_id)
        historical_record.instance.save()
        messages.success(request, f"Reverted {asset.name} successfully.")
        return redirect('asset-history', pk=pk)

class SignUpView(CreateView):
    form_class = CustomCreationForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('dashboard')

    def form_valid(self, form):
        # This ensures the message actually triggers on a successful POST
        response = super().form_valid(form)
        messages.success(self.request, self.success_message)
        return response