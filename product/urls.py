from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views


urlpatterns = [
    # Product management (Seller side control)
    path("add/", views.add_new_product, name="add_new_product"),
    path("edit/<slug:slug>/", views.edit_seller_product, name="edit_seller_product"),
    path("delete/<slug:slug>/", views.delete_seller_product, name="delete_seller_product"),

    # Storefront (Products control)
    path("", views.product_list, name="product_list"),  # all products + search
    # path("load-more/<slug:category_slug>/", views.load_more_products, name="load_more_products"),
    
    
    # Dynamic product and category paths (multi-level)
    
    path("p/<path:category_path>/<slug:product_slug>/", views.product_details, name="product_details"),
    path("c/<path:category_path>/", views.product_list_by_category, name="product_list_by_category"),

    # Categories (static pages for all categories)
    path("category/", views.category_list, name="category_list"),
    path("category/<slug:category_slug>/", views.category_detail, name="category_detail"),
    path("store_list2/", views.store_list2, name="store_list2"),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)    # Serve media files during development