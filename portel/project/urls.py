from django.urls import path
from . import views

urlpatterns = [
    path('Login/', views.Login, name='Login'),
    path('registration/', views.registration, name='registration'),
    path('', views.home, name='home'),
    path('course/', views.course_view, name='course'),
    path('purchase/<int:course_id>/', views.purchase_course, name='purchase'),
    path('contacts/', views.contacts, name='contacts'),
    path('profile/', views.profile, name='profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),

    path('logout/', views.logout, name='logout'),
    path('delete/<int:id>/', views.deletes, name='delete_purchase'),
    path('admins/', views.admin_page, name='new_admin'),
    path('admin-course/', views.admin_course_page, name='admin_course_page'),
    path('admin-course/delete/<int:id>/', views.admin_delete_course, name='admin_delete_course'),
    path('admin-user/delete/<int:id>/', views.admin_delete_user, name='admin_delete_user'),
    path('status/<int:id>/', views.status, name='status'),
    path('adminadd/', views.admin_add_admin,name='adminadd')
    
    
]

