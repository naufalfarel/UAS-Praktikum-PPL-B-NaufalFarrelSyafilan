from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from borrowing.models import Item, Borrow, Notification

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed database dengan data awal'

    def handle(self, *args, **kwargs):
        # Admin
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@iborrow.ac.id',
                password='admin123',
                first_name='Admin',
                last_name='IBorrow',
                role='admin',
            )
            self.stdout.write(self.style.SUCCESS('✓ Admin dibuat'))

        # Staf
        if not User.objects.filter(username='staf').exists():
            User.objects.create_user(
                username='staf',
                email='staf@iborrow.ac.id',
                password='staf123',
                first_name='Staf',
                last_name='Lab',
                role='staf',
                nim_nip='NIP001',
            )
            self.stdout.write(self.style.SUCCESS('✓ Staf dibuat'))

        # Mahasiswa
        if not User.objects.filter(username='mahasiswa').exists():
            User.objects.create_user(
                username='mahasiswa',
                email='mahasiswa@iborrow.ac.id',
                password='mhs123',
                first_name='Aulia',
                last_name='Rahman',
                role='mahasiswa',
                nim_nip='2201234567',
            )
            self.stdout.write(self.style.SUCCESS('✓ Mahasiswa dibuat'))

        # Alat
        items_data = [
            {'code': 'ALT-001', 'name': 'Oscilloscope Digital', 'category': 'elektronik', 'stock_total': 5, 'stock_available': 5, 'condition': 'baik', 'location': 'Rak A-1', 'description': 'Oscilloscope 4 channel 200MHz'},
            {'code': 'ALT-002', 'name': 'Multimeter Digital', 'category': 'elektronik', 'stock_total': 10, 'stock_available': 10, 'condition': 'baik', 'location': 'Rak A-2', 'description': 'Multimeter auto-range'},
            {'code': 'ALT-003', 'name': 'Laptop Dell Latitude', 'category': 'komputer', 'stock_total': 8, 'stock_available': 8, 'condition': 'baik', 'location': 'Rak B-1', 'description': 'Laptop i5 Gen 12, RAM 16GB'},
            {'code': 'ALT-004', 'name': 'Raspberry Pi 4', 'category': 'komputer', 'stock_total': 6, 'stock_available': 6, 'condition': 'baik', 'location': 'Rak B-2', 'description': 'Raspberry Pi 4 Model B 4GB RAM'},
            {'code': 'ALT-005', 'name': 'Mikrotik Router', 'category': 'jaringan', 'stock_total': 4, 'stock_available': 4, 'condition': 'baik', 'location': 'Rak C-1', 'description': 'Mikrotik RB941 hAP lite'},
            {'code': 'ALT-006', 'name': 'Kamera DSLR Canon', 'category': 'optik', 'stock_total': 3, 'stock_available': 3, 'condition': 'baik', 'location': 'Rak D-1', 'description': 'Canon EOS 800D kit 18-55mm'},
            {'code': 'ALT-007', 'name': 'Arduino Uno', 'category': 'elektronik', 'stock_total': 15, 'stock_available': 15, 'condition': 'baik', 'location': 'Rak A-3', 'description': 'Arduino Uno R3'},
            {'code': 'ALT-008', 'name': 'Solder Station', 'category': 'elektronik', 'stock_total': 6, 'stock_available': 6, 'condition': 'baik', 'location': 'Rak A-4', 'description': 'Soldering station 60W'},
            {'code': 'ALT-009', 'name': 'Switch Managed 24 Port', 'category': 'jaringan', 'stock_total': 2, 'stock_available': 2, 'condition': 'baik', 'location': 'Rak C-2', 'description': 'Cisco Catalyst 2960'},
            {'code': 'ALT-010', 'name': 'Sensor Kit Arduino', 'category': 'elektronik', 'stock_total': 10, 'stock_available': 10, 'condition': 'baik', 'location': 'Rak A-5', 'description': 'Paket 37 sensor untuk Arduino'},
        ]

        for data in items_data:
            if not Item.objects.filter(code=data['code']).exists():
                Item.objects.create(**data)
                self.stdout.write(self.style.SUCCESS(f"✓ Alat '{data['name']}' dibuat"))

        self.stdout.write(self.style.SUCCESS('\n✅ Seeding selesai!'))
        self.stdout.write('\nAkun tersedia:')
        self.stdout.write('  Admin    : username=admin, password=admin123')
        self.stdout.write('  Staf     : username=staf, password=staf123')
        self.stdout.write('  Mahasiswa: username=mahasiswa, password=mhs123')
