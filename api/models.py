from django.db import models

from api.middleware import get_current_tenant


class Order(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    from .middleware import get_current_tenant

class TenantManager(models.Manager):
    def get_queryset(self):
        tenant_id = get_current_tenant()
        if not tenant_id:
            return super().get_queryset().none()
        return super().get_queryset().filter(tenant_id=tenant_id)

class Tenant(models.Model):
    name = models.CharField(max_length=50)

class TenantOrder(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    title = models.CharField(max_length=50)
    
    objects = TenantManager()