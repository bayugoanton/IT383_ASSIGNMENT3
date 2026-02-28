from django.urls import path
from .views import (
    DashboardView, 
    AssetListView, 
    AssetCreateView, 
    AssetUpdateView, 
    AssetDeleteView, 
    AssetHistoryView, 
    AssetRevertView,
    SignUpView,
    export_assets_csv, 
    MaintenanceCreateView
)

urlpatterns = [
    # Main Dashboard and Inventory
    path('', DashboardView.as_view(), name='dashboard'),
    path('list/', AssetListView.as_view(), name='asset-list'),
    
    # Asset Management (CRUD)
    path('create/', AssetCreateView.as_view(), name='asset-create'),
    path('update/<int:pk>/', AssetUpdateView.as_view(), name='asset-update'),
    path('delete/<int:pk>/', AssetDeleteView.as_view(), name='asset-delete'),
    
    # Audit & History (Simple History)
    path('<int:pk>/history/', AssetHistoryView.as_view(), name='asset-history'),
    path('<int:pk>/history/<int:history_id>/revert/', AssetRevertView.as_view(), name='asset-revert'),
    
    # Part 2: Maintenance Tracking
    path('asset/<int:pk>/maintenance/', MaintenanceCreateView.as_view(), name='maintenance-create'),
    
    # Part 3: Data Export
    path('export/csv/', export_assets_csv, name='export-assets-csv'),
    
    # User Management (The fix for your "NoReverseMatch" error)
    path('register/', SignUpView.as_view(), name='register'),
]