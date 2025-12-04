# from .models import ProductCategory


# def categories_processor(request):
    
#     return {
#     "all_categories": ProductCategory.objects.filter(parent__isnull=True).exclude(name="Uncategorized").order_by('name')
# }