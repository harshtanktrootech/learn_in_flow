from rest_framework.routers import DefaultRouter

from courses.views import CategoryViewSet, CourseViewSet, LessonViewSet


router = DefaultRouter()

router.register("categories", CategoryViewSet, basename="category")
router.register("courses", CourseViewSet, basename="course")
router.register("lessons", LessonViewSet, basename="lesson")

urlpatterns = router.urls