from rest_framework.routers import DefaultRouter

from .views import CalleViewSet, ReporteViewSet

router = DefaultRouter()
router.register("calles", CalleViewSet)
router.register("reportes", ReporteViewSet)
urlpatterns = router.urls
