import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from inventory.models import Product

class ScannerConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'scanner_{self.room_name}'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # Receive message from WebSocket
    async def receive(self, text_data):
        try:
            text_data_json = json.loads(text_data)
            message_type = text_data_json.get('type')
            
            if message_type == 'barcode_scan':
                barcode = text_data_json.get('barcode')
                user_id = text_data_json.get('user_id')
                
                # Look up product by barcode
                product_data = await self.get_product_by_barcode(barcode)
                
                # Send message to room group
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'barcode_result',
                        'barcode': barcode,
                        'product': product_data,
                        'user_id': user_id,
                        'timestamp': text_data_json.get('timestamp')
                    }
                )
            elif message_type == 'scanner_status':
                # Handle scanner status updates
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'status_update',
                        'status': text_data_json.get('status'),
                        'user_id': text_data_json.get('user_id')
                    }
                )
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Invalid JSON format'
            }))
        except Exception as e:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': str(e)
            }))

    # Receive message from room group
    async def barcode_result(self, event):
        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'barcode_result',
            'barcode': event['barcode'],
            'product': event['product'],
            'user_id': event['user_id'],
            'timestamp': event['timestamp']
        }))

    async def status_update(self, event):
        # Send status update to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'status_update',
            'status': event['status'],
            'user_id': event['user_id']
        }))

    @database_sync_to_async
    def get_product_by_barcode(self, barcode):
        try:
            product = Product.objects.get(barcode=barcode)
            return {
                'id': product.id,
                'name': product.name,
                'sku': product.sku,
                'barcode': product.barcode,
                'unit_price': float(product.unit_price),
                'category': product.category.name if product.category else None,
                'found': True
            }
        except Product.DoesNotExist:
            return {
                'barcode': barcode,
                'found': False,
                'message': 'Product not found'
            }
        except Exception as e:
            return {
                'barcode': barcode,
                'found': False,
                'error': str(e)
            }