from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from sistema_escolar_api.models import Administradores, Alumnos, Maestros, Evento
from django.contrib.auth.models import Group


class Command(BaseCommand):
    help = "Insertar datos demo para el sistema escolar"

    def handle(self, *args, **options):
        # Crear grupos de roles
        for role_name in ["alumno", "maestro", "administrador"]:
            Group.objects.get_or_create(name=role_name)

        # Crear superusuario si no existe
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser(
                username="admin",
                email="admin@admin.com",
                password="admin123",
            )
            self.stdout.write(self.style.SUCCESS("Superusuario 'admin' creado con contraseña 'admin123'"))
        else:
            self.stdout.write("Superusuario 'admin' ya existe")

        # Usuarios base + lotes
        alumno_users = []
        maestro_users = []

        for i in range(1, 11):
            username = f"alumno{i}"
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"email": f"{username}@example.com"}
            )
            # Siempre establecer contraseña para asegurar que es la correcta
            user.set_password("alumno123")
            user.save()
            alumno_users.append(user)

        for i in range(1, 11):
            username = f"maestro{i}"
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"email": f"{username}@example.com"}
            )
            # Siempre establecer contraseña para asegurar que es la correcta
            user.set_password("maestro123")
            user.save()
            maestro_users.append(user)

        admin_user = User.objects.get(username="admin")
        admin_group = Group.objects.get(name="administrador")
        admin_user.groups.add(admin_group)

        # Perfiles vinculados
        Administradores.objects.get_or_create(user=admin_user, defaults={
            "clave_admin": "ADM-001",
            "telefono": "555-000-0000",
            "rfc": "ADM000000000",
            "edad": 30,
            "ocupacion": "Administrador"
        })

        alumno_group = Group.objects.get(name="alumno")
        for idx, user in enumerate(alumno_users, start=1):
            Alumnos.objects.get_or_create(user=user, defaults={
                "clave_alumno": f"AL-{idx:03d}",
                "telefono": f"555-111-{idx:04d}",
                "curp": f"CURPAL{idx:04d}",
                "rfc": f"RFCAL{idx:04d}",
                "edad": 18 + (idx % 5),
                "ocupacion": "Estudiante"
            })
            user.groups.add(alumno_group)

        areas = ["Matemáticas", "Física", "Historia", "Biología", "Computación"]
        maestro_group = Group.objects.get(name="maestro")
        for idx, user in enumerate(maestro_users, start=1):
            Maestros.objects.get_or_create(user=user, defaults={
                "clave_maestro": f"MA-{idx:03d}",
                "telefono": f"555-222-{idx:04d}",
                "curp": f"CURPMA{idx:04d}",
                "rfc": f"RFCMA{idx:04d}",
                "cubiculo": f"B-{200+idx}",
                "edad": 30 + (idx % 20),
                "area_investigacion": areas[idx % len(areas)],
                "materias_json": "{\"materias\":[\"Álgebra\",\"Cálculo\"]}"
            })
            user.groups.add(maestro_group)

        # Evento demo
        Evento.objects.get_or_create(nombre_evento="Feria Académica", defaults={
            "tipo_evento": "Academico",
            "fecha_evento": timezone.now(),
            "hora_inicio": timezone.now().time(),
            "hora_final": timezone.now().time(),
            "lugar": "Auditorio Principal",
            "publico_json": "{\"perfil\":\"general\"}",
            "programa_educativo": "Ingeniería",
            "responsable_evento": "Coordinación Académica",
            "descripcion": "Evento de presentación de proyectos estudiantiles",
            "cupo": 200
        })

        # Más eventos
        nombres = [
            "Semana de la Ciencia",
            "Congreso de Historia",
            "Taller de Programación",
            "Feria de Empleo",
            "Encuentro Deportivo",
            "Simposio de Investigación",
            "Festival Cultural",
            "Conferencia de Tecnología",
            "Día de la Innovación"
        ]
        for i, nombre in enumerate(nombres, start=1):
            Evento.objects.get_or_create(nombre_evento=nombre, defaults={
                "tipo_evento": "Academico" if i % 2 else "Cultural",
                "fecha_evento": timezone.now(),
                "hora_inicio": timezone.now().time(),
                "hora_final": timezone.now().time(),
                "lugar": f"Sala {i}",
                "publico_json": "{\"perfil\":\"general\"}",
                "programa_educativo": "General",
                "responsable_evento": "Dirección",
                "descripcion": f"Evento {nombre}",
                "cupo": 100 + i * 50
            })

        self.stdout.write(self.style.SUCCESS("Datos demo insertados correctamente"))
