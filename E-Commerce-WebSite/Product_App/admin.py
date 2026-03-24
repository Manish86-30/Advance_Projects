from django.contrib import admin
from .models import Product, Variation, ReviewRating, ProductImage, NewsletterSubscriber, Contact, FAQ
from django.utils.html import format_html



class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


"""


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="60" />', obj.image.url)
        return ""

"""

class ProductAdmin(admin.ModelAdmin):
    list_display = ('product_name', 'price', 'stock', 'category', 'modified_date', 'is_available')
    list_filter = ('category', 'is_available')
    search_fields = ('product_name', 'description')
    prepopulated_fields = {'slug': ('product_name',)}
    inlines = [ProductImageInline]


class VariationAdmin(admin.ModelAdmin):
    list_display = ('product', 'variation_category', 'variation_value', 'is_active', 'created_date')
    list_filter = ('variation_category', 'is_active')
    search_fields = ('product__product_name', 'variation_value')


class ReviewRatingAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'status', 'created_at')
    list_filter = ('status', 'rating')
    search_fields = ('product__product_name', 'user__email', 'subject')


class NewletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'created_at')


class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'created_at')
    search_fields = ('name', 'email')



class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'category', 'is_active', 'created_at')
    list_filter = ('category', 'is_active')
    search_fields = ('question', 'answer')


    

admin.site.register(FAQ, FAQAdmin)
admin.site.register(Contact, ContactAdmin)
admin.site.register(NewsletterSubscriber, NewletterSubscriberAdmin)
admin.site.register(Product, ProductAdmin)
admin.site.register(Variation, VariationAdmin)
admin.site.register(ReviewRating, ReviewRatingAdmin)