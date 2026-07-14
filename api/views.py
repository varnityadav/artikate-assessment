from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Order

class OrderSummaryBrokenView(APIView):
    def get(self, request):
        orders = Order.objects.all()
        data = []
        for order in orders:
            # THE PROBLEM: Lazy-loads items for EACH order in the loop. (N+1 Query)
            total = sum(item.price for item in order.items.all())
            data.append({"order_id": order.id, "total": total})
        return Response(data)

class OrderSummaryFixedView(APIView):
    def get(self, request):
        # THE FIX: prefetch_related fetches all related items in exactly ONE additional query.
        orders = Order.objects.prefetch_related('items').all()
        data = []
        for order in orders:
            total = sum(item.price for item in order.items.all())
            data.append({"order_id": order.id, "total": total})
        return Response(data)