from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Calle, Reporte


class PermisosAPIPruebas(APITestCase):
    def test_evidencia_privada(self):
        from io import BytesIO
        from PIL import Image
        from django.core.files.uploadedfile import SimpleUploadedFile
        self.autenticar("vecino_prueba")
        url = reverse("reporte-list")
        def enviar(data):
            return self.client.post(url, {**self.datos_reporte(), "foto": SimpleUploadedFile("foto.jpg", data)}, format="multipart")
        self.assertEqual(enviar(b"error").status_code, 400)
        buf = BytesIO()
        Image.new("RGB", (32, 32)).save(buf, "PNG")
        r = enviar(buf.getvalue())
        self.assertEqual(r.status_code, 201, r.data)
        self.assertTrue(Reporte.objects.get(pk=r.data["id"]).evidencia.startswith(b"\xff\xd8"))
        self.client.credentials()
        for field in ("foto", "evidencia"):
            self.assertNotIn(field, r.data)
            self.assertNotIn(field, self.client.get(reverse("reporte-detail", args=[r.data["id"]])).data)

    @classmethod
    def setUpTestData(cls):
        usuarios = get_user_model()
        usuarios.objects.create_user(username="vecino_prueba", password="Clave-local-de-prueba-728")
        usuarios.objects.create_user(username="personal_sin_permiso", password="Clave-local-de-prueba-728", is_staff=True)
        usuarios.objects.create_superuser(username="admin_prueba", password="Clave-local-de-prueba-728")
        cls.calle = Calle.objects.create(nombre="Calle de prueba")
        cls.reporte = Reporte.objects.create(calle=cls.calle, tipo=Reporte.Tipo.TAPADA, descripcion="Dato de prueba")

    def autenticar(self, usuario):
        response = self.client.post(reverse("token_obtain_pair"), {
            "username": usuario,
            "password": "Clave-local-de-prueba-728",
        }, format="json")
        self.assertEqual(response.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")

    def datos_reporte(self):
        return {"calle_id": self.calle.pk, "tipo": "tapada", "gravedad": 2,
                "descripcion": "Segundo reporte de prueba", "estado": "atendido"}

    def test_visitante_lee_sin_cuenta(self):
        self.assertEqual(self.client.get(reverse("reporte-list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("calle-list")).status_code, 200)

    def test_visitante_no_crea(self):
        r = self.client.post(reverse("reporte-list"), self.datos_reporte(), format="json")
        self.assertEqual(r.status_code, 401)
        self.assertEqual(Reporte.objects.count(), 1)

    def test_vecino_crea_solo_en_estado_pendiente(self):
        self.autenticar("vecino_prueba")
        r = self.client.post(reverse("reporte-list"), self.datos_reporte(), format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Reporte.objects.get(pk=r.data["id"]).estado, "pendiente")

    def test_vecino_no_modera(self):
        self.autenticar("vecino_prueba")
        url = reverse("reporte-detail", args=[self.reporte.pk])
        self.assertEqual(self.client.patch(url, {"estado": "revisado"}, format="json").status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 403)
        self.reporte.refresh_from_db()
        self.assertEqual(self.reporte.estado, "pendiente")

    def test_staff_sin_permiso_no_modera(self):
        self.autenticar("personal_sin_permiso")
        url = reverse("reporte-detail", args=[self.reporte.pk])
        self.assertEqual(self.client.patch(url, {"estado": "revisado"}, format="json").status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 403)

    def test_admin_cambia_solo_estado_y_elimina(self):
        self.autenticar("admin_prueba")
        url = reverse("reporte-detail", args=[self.reporte.pk])
        self.assertEqual(self.client.patch(url, {}, format="json").status_code, 400)
        self.assertEqual(self.client.patch(url, {"estado": "revisado", "descripcion": "otro"}, format="json").status_code, 400)
        r = self.client.patch(url, {"estado": "revisado"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["estado"], "revisado")
        self.reporte.refresh_from_db()
        self.assertEqual(self.reporte.estado, "revisado")
        self.assertEqual(self.reporte.descripcion, "Dato de prueba")
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(Reporte.objects.filter(pk=self.reporte.pk).exists())


class AvisoReportePruebas(APITestCase):
    def test_solo_un_aviso_al_crear_y_ninguno_al_editar(self):
        calle = Calle.objects.create(nombre="Calle de prueba de señales")
        with self.assertLogs("reportes.eventos", level="INFO") as avisos:
            with self.captureOnCommitCallbacks(execute=True) as pendientes:
                reporte = Reporte.objects.create(calle=calle, tipo=Reporte.Tipo.TAPADA, descripcion="Dato de prueba")
                reporte.estado = Reporte.Estado.REVISADO
                reporte.save(update_fields=["estado"])
                self.assertEqual(avisos.output, [])
        self.assertEqual(len(pendientes), 1)
        self.assertEqual(avisos.output, [f"INFO:reportes.eventos:Nuevo reporte registrado (ID: {reporte.pk})."])

    def test_guardado_de_fixture_no_avisa(self):
        calle = Calle.objects.create(nombre="Calle de prueba de fixture")
        with self.captureOnCommitCallbacks(execute=True) as pendientes:
            Reporte(calle=calle, tipo=Reporte.Tipo.TAPADA, descripcion="Dato de prueba", creado=timezone.now()).save_base(raw=True)
        self.assertEqual(pendientes, [])
