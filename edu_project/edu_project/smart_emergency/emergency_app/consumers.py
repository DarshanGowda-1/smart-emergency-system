from channels.generic.websocket import AsyncJsonWebsocketConsumer

class AlertsConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add('alerts', self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard('alerts', self.channel_name)

    async def alert_message(self, event):
        # event contains 'type' and 'alert'
        # Wrap the payload in an `alert` envelope so frontend parsing is consistent
        await self.send_json({'alert': event.get('alert', {})})


class AlertDetailConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.alert_id = self.scope['url_route']['kwargs'].get('alert_id')
        self.group_name = f'alert_{self.alert_id}'
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def alert_message(self, event):
        await self.send_json({'alert': event.get('alert', {})})
