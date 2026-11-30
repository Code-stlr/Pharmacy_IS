from django.db import connection, DatabaseError
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from pharmacy import api, auth, admin_api
from pharmacy.neon_account_views import CompleteAccountView, LinkAccountView
from pharmacy.account_views import DeleteAccountView, EmailStatusView
from search_engine.views import metasearch
from drf_spectacular.utils import extend_schema
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@extend_schema(responses={200: dict, 503: dict}, auth=[])
@api_view(["GET"])
@permission_classes([AllowAny])
def health(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except DatabaseError:
        return Response({"status": "unavailable"}, status=503)
    return Response({"status": "ok"})


@extend_schema(responses=dict, auth=[])
@api_view(["GET"])
@permission_classes([AllowAny])
def auth_config(request):
    from django.conf import settings
    return Response({"neonAuthUrl": settings.NEON_AUTH_URL})


router = DefaultRouter()
for prefix, view in [("patients", api.PatientViewSet), ("allergies", api.AllergyViewSet), ("categories", api.CategoryViewSet), ("suppliers", api.SupplierViewSet), ("doctors", api.DoctorViewSet), ("medications", api.MedicationViewSet), ("batches", api.BatchViewSet), ("prescriptions", api.PrescriptionViewSet), ("dispensings", api.DispensingViewSet)]:
    router.register(prefix, view)
router.register("stock", api.StockViewSet, basename="stock")
router.register("branches", api.BranchListViewSet, basename="branches")
router.register(
    "stock-requests",
    api.StockRequestViewSet,
    basename="stock-requests",
)

for prefix, view in [('users', admin_api.AdminUserViewSet), ('branches', admin_api.AdminBranchViewSet), ('categories', admin_api.AdminCategoryViewSet), ('suppliers', admin_api.AdminSupplierViewSet), ('doctors', admin_api.AdminDoctorViewSet), ('medications', admin_api.AdminMedicationViewSet), ('patients', admin_api.AdminPatientViewSet)]:
    router.register('admin/' + prefix, view, basename='admin-' + prefix)

urlpatterns = [
    path("api/auth/csrf/", auth.csrf),
    path("api/auth/config/", auth_config),
    path("api/auth/login/", auth.LoginView.as_view()),
    path("api/auth/register/", auth.RegisterView.as_view()),
    path("api/auth/email-status/", EmailStatusView.as_view()),
    path("api/auth/account/", DeleteAccountView.as_view()),
    path("api/auth/complete/", CompleteAccountView.as_view()),
    path("api/auth/link-legacy/", LinkAccountView.as_view()),
    path("api/auth/logout/", auth.LogoutView.as_view()),
    path("api/auth/me/", auth.MeView.as_view()),
    path("api/auth/branch/", auth.ActiveBranchView.as_view()),
    path("api/auth/patient/", auth.MyPatientView.as_view()),
    path("api/", include(router.urls)),
    path("api/health/", health),
    path("api/metasearch/", metasearch),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema")),
]
