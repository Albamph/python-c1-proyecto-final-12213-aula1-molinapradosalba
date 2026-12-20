# Pruebas de endpoints — OdontoCare

Documento generado automáticamente por `odontocare/cliente/pruebas_endpoints.py` el 20/12/2026 16:36.

Para cada prueba se indica el **endpoint** (ruta completa del servicio REST), el **cuerpo de entrada en JSON**, el rol que hace la petición, el código HTTP esperado y el obtenido, y la respuesta del servidor.

**Resultado: 50 de 50 pruebas correctas.**

- Servicio de usuarios: `http://localhost:5001`
- Servicio de citas: `http://localhost:5002`
- Todas las rutas protegidas reciben la cabecera `Authorization: Bearer <token>`.

## Índice

| # | Prueba | Petición | Rol | Esperado | Obtenido |
|---|---|---|---|---|---|
| 1 | Login correcto de admin | `POST /auth/login` | sin token | 200 | 200 ✅ |
| 2 | Login con contraseña incorrecta | `POST /auth/login` | sin token | 401 | 401 ✅ |
| 3 | Login sin campos obligatorios | `POST /auth/login` | sin token | 400 | 400 ✅ |
| 4 | Ruta protegida sin token | `GET /auth/perfil` | sin token | 401 | 401 ✅ |
| 5 | Ruta protegida con token falso | `GET /auth/perfil` | token falso | 401 | 401 ✅ |
| 6 | Perfil del médico (datos del token) | `GET /auth/perfil` | medico | 200 | 200 ✅ |
| 7 | Registro de usuario autorizado (admin) | `POST /auth/registro` | admin | 201 | 201 ✅ |
| 8 | Registro con rol no permitido | `POST /auth/registro` | admin | 400 | 400 ✅ |
| 9 | Crear usuario secretaria | `POST /admin/usuario` | admin | 201 | 201 ✅ |
| 10 | Crear centro (alta individual) | `POST /admin/centros` | admin | 201 | 201 ✅ |
| 11 | Crear centros (carga masiva JSON) | `POST /admin/centros` | admin | 201 | 201 ✅ |
| 12 | Carga masiva con un registro incorrecto (no se guarda nada) | `POST /admin/centros` | admin | 400 | 400 ✅ |
| 13 | Crear doctor (crea también usuario 'medico') | `POST /admin/doctores` | admin | 201 | 201 ✅ |
| 14 | Crear paciente (crea también usuario 'paciente') | `POST /admin/pacientes` | admin | 201 | 201 ✅ |
| 15 | Crear paciente con datos no válidos | `POST /admin/pacientes` | admin | 400 | 400 ✅ |
| 16 | Crear paciente con username repetido | `POST /admin/pacientes` | admin | 409 | 409 ✅ |
| 17 | Secretaria intenta crear un centro | `POST /admin/centros` | secretaria | 403 | 403 ✅ |
| 18 | Listar doctores con paginación | `GET /admin/doctores?pagina=1&por_pagina=2` | secretaria | 200 | 200 ✅ |
| 19 | Consultar doctor por ID | `GET /admin/doctores/1` | admin | 200 | 200 ✅ |
| 20 | Consultar paciente inexistente | `GET /admin/pacientes/9999` | admin | 404 | 404 ✅ |
| 21 | Un paciente no puede ver la lista de pacientes | `GET /admin/pacientes` | paciente | 403 | 403 ✅ |
| 22 | Listar usuarios filtrando por rol | `GET /admin/usuarios?rol=medico` | admin | 200 | 200 ✅ |
| 23 | Listar pacientes INACTIVOS | `GET /admin/pacientes?estado=INACTIVO` | admin | 200 | 200 ✅ |
| 24 | Modificar el teléfono de un paciente | `PUT /admin/pacientes/2` | admin | 200 | 200 ✅ |
| 25 | Agendar cita (admin) | `POST /citas` | admin | 201 | 201 ✅ |
| 26 | Doble reserva: mismo doctor, misma fecha y hora | `POST /citas` | admin | 409 | 409 ✅ |
| 27 | Doctor inexistente | `POST /citas` | admin | 404 | 404 ✅ |
| 28 | Centro inexistente | `POST /citas` | admin | 404 | 404 ✅ |
| 29 | Paciente INACTIVO | `POST /citas` | admin | 409 | 409 ✅ |
| 30 | Datos no válidos (fecha pasada, motivo corto) | `POST /citas` | admin | 400 | 400 ✅ |
| 31 | El paciente pide cita para sí mismo | `POST /citas` | paciente | 201 | 201 ✅ |
| 32 | El paciente intenta pedir cita para otra persona | `POST /citas` | paciente | 403 | 403 ✅ |
| 33 | La secretaria no puede agendar (rol no permitido) | `POST /citas` | secretaria | 403 | 403 ✅ |
| 34 | Agendar otra cita (admin) | `POST /citas` | admin | 201 | 201 ✅ |
| 35 | Médico: solo ve sus propias citas | `GET /citas` | medico | 200 | 200 ✅ |
| 36 | Médico intenta filtrar por otro doctor | `GET /citas?id_doctor=2` | medico | 403 | 403 ✅ |
| 37 | Secretaria: filtra por fecha | `GET /citas?fecha=2026-12-27` | secretaria | 200 | 200 ✅ |
| 38 | Secretaria intenta filtrar por doctor | `GET /citas?id_doctor=1` | secretaria | 403 | 403 ✅ |
| 39 | Admin: filtra por doctor y estado | `GET /citas?id_doctor=2&estado=Programada` | admin | 200 | 200 ✅ |
| 40 | Admin: filtra por centro, paciente y fecha | `GET /citas?id_centro=2&id_paciente=4&fecha=2026-12-28` | admin | 200 | 200 ✅ |
| 41 | Paciente: ve sus citas | `GET /citas` | paciente | 200 | 200 ✅ |
| 42 | Paciente intenta ver una cita ajena | `GET /citas/2` | paciente | 403 | 403 ✅ |
| 43 | Consultar una cita por ID (secretaria) | `GET /citas/2` | secretaria | 200 | 200 ✅ |
| 44 | Reprogramar una cita (cambiar hora) | `PATCH /citas/2` | secretaria | 200 | 200 ✅ |
| 45 | Cancelar cita (secretaria) | `PUT /citas/2` | secretaria | 200 | 200 ✅ |
| 46 | Cancelar una cita ya cancelada | `PUT /citas/2` | secretaria | 409 | 409 ✅ |
| 47 | Cancelar una cita inexistente | `PUT /citas/9999` | admin | 404 | 404 ✅ |
| 48 | Un médico no puede cancelar citas | `PUT /citas/3` | medico | 403 | 403 ✅ |
| 49 | Eliminar una cita (admin) | `DELETE /citas/3` | admin | 200 | 200 ✅ |
| 50 | Ruta inexistente (error también en JSON) | `GET /no-existe` | admin | 404 | 404 ✅ |

## 1. Autenticación (auth_bp)

### 1. Login correcto de admin

- **Endpoint:** `POST http://localhost:5001/auth/login`
- **Rol:** sin token
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
{
  "username": "admin",
  "password": "Admin1234!"
}
```

**Respuesta:**

```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5c...",
  "tipo": "Bearer",
  "expira_en_segundos": 3600,
  "usuario": {
    "id_usuario": 1,
    "username": "admin",
    "rol": "admin"
  }
}
```

### 2. Login con contraseña incorrecta

- **Endpoint:** `POST http://localhost:5001/auth/login`
- **Rol:** sin token
- **Código esperado / obtenido:** 401 / 401 ✅

**Entrada (JSON):**

```json
{
  "username": "admin",
  "password": "incorrecta"
}
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 401,
  "mensaje": "Usuario o contraseña incorrectos."
}
```

### 3. Login sin campos obligatorios

- **Endpoint:** `POST http://localhost:5001/auth/login`
- **Rol:** sin token
- **Código esperado / obtenido:** 400 / 400 ✅

**Entrada (JSON):**

```json
{
  "username": "admin"
}
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 400,
  "mensaje": "Datos no válidos.",
  "detalles": {
    "password": "Campo obligatorio."
  }
}
```

### 4. Ruta protegida sin token

- **Endpoint:** `GET http://localhost:5001/auth/perfil`
- **Rol:** sin token
- **Código esperado / obtenido:** 401 / 401 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 401,
  "mensaje": "Falta el token. Envía la cabecera 'Authorization: Bearer <token>'."
}
```

### 5. Ruta protegida con token falso

- **Endpoint:** `GET http://localhost:5001/auth/perfil`
- **Rol:** token falso
- **Código esperado / obtenido:** 401 / 401 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 401,
  "mensaje": "Token inválido."
}
```

### 6. Perfil del médico (datos del token)

- **Endpoint:** `GET http://localhost:5001/auth/perfil`
- **Rol:** medico
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "sub": "3",
  "username": "dra.puig",
  "rol": "medico",
  "id_doctor": 1
}
```

### 7. Registro de usuario autorizado (admin)

- **Endpoint:** `POST http://localhost:5001/auth/registro`
- **Rol:** admin
- **Código esperado / obtenido:** 201 / 201 ✅

**Entrada (JSON):**

```json
{
  "username": "secretaria.jordi",
  "password": "Secretaria2028",
  "rol": "secretaria"
}
```

**Respuesta:**

```json
{
  "id_usuario": 13,
  "username": "secretaria.jordi",
  "rol": "secretaria"
}
```

### 8. Registro con rol no permitido

- **Endpoint:** `POST http://localhost:5001/auth/registro`
- **Rol:** admin
- **Código esperado / obtenido:** 400 / 400 ✅

**Entrada (JSON):**

```json
{
  "username": "intrus",
  "password": "Contrasenya1",
  "rol": "superadmin"
}
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 400,
  "mensaje": "Datos no válidos.",
  "detalles": {
    "rol": "Valor no permitido. Opciones: ['admin', 'secretaria']."
  }
}
```

## 2. Administración (admin_bp)

### 9. Crear usuario secretaria

- **Endpoint:** `POST http://localhost:5001/admin/usuario`
- **Rol:** admin
- **Código esperado / obtenido:** 201 / 201 ✅

**Entrada (JSON):**

```json
{
  "username": "secretaria.eva",
  "password": "Secretaria2029",
  "rol": "secretaria"
}
```

**Respuesta:**

```json
{
  "id_usuario": 14,
  "username": "secretaria.eva",
  "rol": "secretaria"
}
```

### 10. Crear centro (alta individual)

- **Endpoint:** `POST http://localhost:5001/admin/centros`
- **Rol:** admin
- **Código esperado / obtenido:** 201 / 201 ✅

**Entrada (JSON):**

```json
{
  "nombre": "OdontoCare Badalona",
  "direccion": "Carrer del Mar 3, Badalona"
}
```

**Respuesta:**

```json
{
  "id_centro": 4,
  "nombre": "OdontoCare Badalona",
  "direccion": "Carrer del Mar 3, Badalona"
}
```

### 11. Crear centros (carga masiva JSON)

- **Endpoint:** `POST http://localhost:5001/admin/centros`
- **Rol:** admin
- **Código esperado / obtenido:** 201 / 201 ✅

**Entrada (JSON):**

```json
[
  {
    "nombre": "OdontoCare Girona",
    "direccion": "Plaça Catalunya 1, Girona"
  },
  {
    "nombre": "OdontoCare Lleida",
    "direccion": "Rambla Ferran 8, Lleida"
  }
]
```

**Respuesta:**

```json
{
  "creados": 2,
  "elementos": [
    {
      "id_centro": 5,
      "nombre": "OdontoCare Girona",
      "direccion": "Plaça Catalunya 1, Girona"
    },
    {
      "id_centro": 6,
      "nombre": "OdontoCare Lleida",
      "direccion": "Rambla Ferran 8, Lleida"
    }
  ]
}
```

### 12. Carga masiva con un registro incorrecto (no se guarda nada)

- **Endpoint:** `POST http://localhost:5001/admin/centros`
- **Rol:** admin
- **Código esperado / obtenido:** 400 / 400 ✅

**Entrada (JSON):**

```json
[
  {
    "nombre": "OdontoCare Reus",
    "direccion": "Raval 5, Reus"
  },
  {
    "nombre": "OdontoCare Vic"
  }
]
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 400,
  "mensaje": "Datos no válidos.",
  "detalles": {
    "1": {
      "direccion": "Campo obligatorio."
    }
  }
}
```

### 13. Crear doctor (crea también usuario 'medico')

- **Endpoint:** `POST http://localhost:5001/admin/doctores`
- **Rol:** admin
- **Código esperado / obtenido:** 201 / 201 ✅

**Entrada (JSON):**

```json
{
  "nombre": "Marta Riera",
  "especialidad": "Implantologia",
  "username": "dra.riera",
  "password": "DoctoraRiera2027"
}
```

**Respuesta:**

```json
{
  "id_doctor": 5,
  "id_usuario": 15,
  "nombre": "Marta Riera",
  "especialidad": "Implantologia"
}
```

### 14. Crear paciente (crea también usuario 'paciente')

- **Endpoint:** `POST http://localhost:5001/admin/pacientes`
- **Rol:** admin
- **Código esperado / obtenido:** 201 / 201 ✅

**Entrada (JSON):**

```json
{
  "nombre": "Joan Prat",
  "telefono": "600123099",
  "estado": "ACTIVO",
  "username": "pac.prat",
  "password": "PacientPrat1"
}
```

**Respuesta:**

```json
{
  "id_paciente": 7,
  "id_usuario": 16,
  "nombre": "Joan Prat",
  "telefono": "600123099",
  "estado": "ACTIVO"
}
```

### 15. Crear paciente con datos no válidos

- **Endpoint:** `POST http://localhost:5001/admin/pacientes`
- **Rol:** admin
- **Código esperado / obtenido:** 400 / 400 ✅

**Entrada (JSON):**

```json
{
  "nombre": "Sense Telèfon",
  "telefono": "abc",
  "estado": "DE BAIXA",
  "username": "pac.x",
  "password": "123"
}
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 400,
  "mensaje": "Datos no válidos.",
  "detalles": {
    "telefono": "Mínimo 9 caracteres.",
    "estado": "Valor no permitido. Opciones: ['ACTIVO', 'INACTIVO'].",
    "password": "Mínimo 8 caracteres."
  }
}
```

### 16. Crear paciente con username repetido

- **Endpoint:** `POST http://localhost:5001/admin/pacientes`
- **Rol:** admin
- **Código esperado / obtenido:** 409 / 409 ✅

**Entrada (JSON):**

```json
{
  "nombre": "Anna Garcia 2",
  "telefono": "600123001",
  "username": "pac.garcia",
  "password": "PacientGarcia1"
}
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 409,
  "mensaje": "Registro duplicado.",
  "detalles": {
    "username": "'pac.garcia' ya existe."
  }
}
```

### 17. Secretaria intenta crear un centro

- **Endpoint:** `POST http://localhost:5001/admin/centros`
- **Rol:** secretaria
- **Código esperado / obtenido:** 403 / 403 ✅

**Entrada (JSON):**

```json
{
  "nombre": "Centre pirata",
  "direccion": "?"
}
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 403,
  "mensaje": "No tienes permiso para esta operación.",
  "detalles": {
    "rol": "secretaria",
    "roles_permitidos": [
      "admin"
    ]
  }
}
```

### 18. Listar doctores con paginación

- **Endpoint:** `GET http://localhost:5001/admin/doctores?pagina=1&por_pagina=2`
- **Rol:** secretaria
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "elementos": [
    {
      "id_doctor": 1,
      "id_usuario": 3,
      "nombre": "Laia Puig",
      "especialidad": "Odontologia general"
    },
    {
      "id_doctor": 2,
      "id_usuario": 4,
      "nombre": "Jordi Ferrer",
      "especialidad": "Ortodòncia"
    }
  ],
  "paginacion": {
    "pagina": 1,
    "por_pagina": 2,
    "total": 5,
    "paginas": 3
  }
}
```

### 19. Consultar doctor por ID

- **Endpoint:** `GET http://localhost:5001/admin/doctores/1`
- **Rol:** admin
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "id_doctor": 1,
  "id_usuario": 3,
  "nombre": "Laia Puig",
  "especialidad": "Odontologia general"
}
```

### 20. Consultar paciente inexistente

- **Endpoint:** `GET http://localhost:5001/admin/pacientes/9999`
- **Rol:** admin
- **Código esperado / obtenido:** 404 / 404 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 404,
  "mensaje": "Paciente con id 9999 no encontrado."
}
```

### 21. Un paciente no puede ver la lista de pacientes

- **Endpoint:** `GET http://localhost:5001/admin/pacientes`
- **Rol:** paciente
- **Código esperado / obtenido:** 403 / 403 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 403,
  "mensaje": "No tienes permiso para esta operación.",
  "detalles": {
    "rol": "paciente",
    "roles_permitidos": [
      "admin",
      "secretaria",
      "servicio"
    ]
  }
}
```

### 22. Listar usuarios filtrando por rol

- **Endpoint:** `GET http://localhost:5001/admin/usuarios?rol=medico`
- **Rol:** admin
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "elementos": [
    {
      "id_usuario": 3,
      "username": "dra.puig",
      "rol": "medico"
    },
    {
      "id_usuario": 4,
      "username": "dr.ferrer",
      "rol": "medico"
    },
    {
      "id_usuario": 5,
      "username": "dra.vidal",
      "rol": "medico"
    },
    {
      "id_usuario": 6,
      "username": "dr.serra",
      "rol": "medico"
    },
    {
      "id_usuario": 15,
      "username": "dra.riera",
      "rol": "medico"
    }
  ],
  "paginacion": {
    "pagina": 1,
    "por_pagina": 10,
    "total": 5,
    "paginas": 1
  }
}
```

### 23. Listar pacientes INACTIVOS

- **Endpoint:** `GET http://localhost:5001/admin/pacientes?estado=INACTIVO`
- **Rol:** admin
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "elementos": [
    {
      "id_paciente": 6,
      "id_usuario": 12,
      "nombre": "Oriol Costa",
      "telefono": "600123006",
      "estado": "INACTIVO"
    }
  ],
  "paginacion": {
    "pagina": 1,
    "por_pagina": 10,
    "total": 1,
    "paginas": 1
  }
}
```

### 24. Modificar el teléfono de un paciente

- **Endpoint:** `PUT http://localhost:5001/admin/pacientes/2`
- **Rol:** admin
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
{
  "telefono": "611222333"
}
```

**Respuesta:**

```json
{
  "id_paciente": 2,
  "id_usuario": 8,
  "nombre": "Marc Martínez",
  "telefono": "611222333",
  "estado": "ACTIVO"
}
```

## 3. Citas (citas_bp) — se comunica con el servicio de usuarios por REST

### 25. Agendar cita (admin)

- **Endpoint:** `POST http://localhost:5002/citas`
- **Rol:** admin
- **Código esperado / obtenido:** 201 / 201 ✅

**Entrada (JSON):**

```json
{
  "fecha": "2026-12-27T09:00",
  "motivo": "Limpieza dental",
  "id_doctor": 1,
  "id_centro": 1,
  "id_paciente": 2
}
```

**Respuesta:**

```json
{
  "id_cita": 2,
  "fecha": "2026-12-27T09:00",
  "motivo": "Limpieza dental",
  "estado": "Programada",
  "id_paciente": 2,
  "id_doctor": 1,
  "id_centro": 1,
  "id_usuario_registra": 1,
  "creada_en": "2026-12-20T15:36:51",
  "actualizada_en": "2026-12-20T15:36:51",
  "detalle": {
    "doctor": {
      "nombre": "Laia Puig",
      "especialidad": "Odontologia general"
    },
    "paciente": {
      "nombre": "Marc Martínez"
    },
    "centro": {
      "nombre": "OdontoCare Sants",
      "direccion": "Carrer de Sants 120, 08014 Barcelona"
    }
  }
}
```

### 26. Doble reserva: mismo doctor, misma fecha y hora

- **Endpoint:** `POST http://localhost:5002/citas`
- **Rol:** admin
- **Código esperado / obtenido:** 409 / 409 ✅

**Entrada (JSON):**

```json
{
  "fecha": "2026-12-27T09:00",
  "motivo": "Revisión",
  "id_doctor": 1,
  "id_centro": 2,
  "id_paciente": 3
}
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 409,
  "mensaje": "El doctor ya tiene una cita a esa fecha y hora (doble reserva).",
  "detalles": {
    "id_doctor": 1,
    "fecha": "2026-12-27T09:00"
  }
}
```

### 27. Doctor inexistente

- **Endpoint:** `POST http://localhost:5002/citas`
- **Rol:** admin
- **Código esperado / obtenido:** 404 / 404 ✅

**Entrada (JSON):**

```json
{
  "fecha": "2026-12-27T10:00",
  "motivo": "Revisión",
  "id_doctor": 999,
  "id_centro": 1,
  "id_paciente": 3
}
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 404,
  "mensaje": "El doctor 999 no existe."
}
```

### 28. Centro inexistente

- **Endpoint:** `POST http://localhost:5002/citas`
- **Rol:** admin
- **Código esperado / obtenido:** 404 / 404 ✅

**Entrada (JSON):**

```json
{
  "fecha": "2026-12-27T10:00",
  "motivo": "Revisión",
  "id_doctor": 1,
  "id_centro": 999,
  "id_paciente": 3
}
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 404,
  "mensaje": "El centro 999 no existe."
}
```

### 29. Paciente INACTIVO

- **Endpoint:** `POST http://localhost:5002/citas`
- **Rol:** admin
- **Código esperado / obtenido:** 409 / 409 ✅

**Entrada (JSON):**

```json
{
  "fecha": "2026-12-27T10:00",
  "motivo": "Revisión",
  "id_doctor": 1,
  "id_centro": 1,
  "id_paciente": 6
}
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 409,
  "mensaje": "El paciente 6 está INACTIVO y no puede pedir citas."
}
```

### 30. Datos no válidos (fecha pasada, motivo corto)

- **Endpoint:** `POST http://localhost:5002/citas`
- **Rol:** admin
- **Código esperado / obtenido:** 400 / 400 ✅

**Entrada (JSON):**

```json
{
  "fecha": "2020-01-01T10:00",
  "motivo": "x",
  "id_doctor": 1,
  "id_centro": 1,
  "id_paciente": 3
}
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 400,
  "mensaje": "Datos no válidos.",
  "detalles": {
    "motivo": "Mínimo 3 caracteres.",
    "fecha": "La cita debe ser en el futuro."
  }
}
```

### 31. El paciente pide cita para sí mismo

- **Endpoint:** `POST http://localhost:5002/citas`
- **Rol:** paciente
- **Código esperado / obtenido:** 201 / 201 ✅

**Entrada (JSON):**

```json
{
  "fecha": "2026-12-27T11:00",
  "motivo": "Me duele una muela",
  "id_doctor": 2,
  "id_centro": 1
}
```

**Respuesta:**

```json
{
  "id_cita": 3,
  "fecha": "2026-12-27T11:00",
  "motivo": "Me duele una muela",
  "estado": "Programada",
  "id_paciente": 1,
  "id_doctor": 2,
  "id_centro": 1,
  "id_usuario_registra": 7,
  "creada_en": "2026-12-20T15:36:52",
  "actualizada_en": "2026-12-20T15:36:52",
  "detalle": {
    "doctor": {
      "nombre": "Jordi Ferrer",
      "especialidad": "Ortodòncia"
    },
    "paciente": {
      "nombre": "Anna Garcia"
    },
    "centro": {
      "nombre": "OdontoCare Sants",
      "direccion": "Carrer de Sants 120, 08014 Barcelona"
    }
  }
}
```

### 32. El paciente intenta pedir cita para otra persona

- **Endpoint:** `POST http://localhost:5002/citas`
- **Rol:** paciente
- **Código esperado / obtenido:** 403 / 403 ✅

**Entrada (JSON):**

```json
{
  "fecha": "2026-12-27T12:00",
  "motivo": "Revisión",
  "id_doctor": 2,
  "id_centro": 1,
  "id_paciente": 3
}
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 403,
  "mensaje": "Un paciente solo puede pedir citas para sí mismo."
}
```

### 33. La secretaria no puede agendar (rol no permitido)

- **Endpoint:** `POST http://localhost:5002/citas`
- **Rol:** secretaria
- **Código esperado / obtenido:** 403 / 403 ✅

**Entrada (JSON):**

```json
{
  "fecha": "2026-12-27T12:00",
  "motivo": "Revisión",
  "id_doctor": 2,
  "id_centro": 1,
  "id_paciente": 3
}
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 403,
  "mensaje": "No tienes permiso para esta operación.",
  "detalles": {
    "rol": "secretaria",
    "roles_permitidos": [
      "admin",
      "paciente"
    ]
  }
}
```

### 34. Agendar otra cita (admin)

- **Endpoint:** `POST http://localhost:5002/citas`
- **Rol:** admin
- **Código esperado / obtenido:** 201 / 201 ✅

**Entrada (JSON):**

```json
{
  "fecha": "2026-12-28T16:30",
  "motivo": "Ortodoncia: control",
  "id_doctor": 2,
  "id_centro": 2,
  "id_paciente": 4
}
```

**Respuesta:**

```json
{
  "id_cita": 4,
  "fecha": "2026-12-28T16:30",
  "motivo": "Ortodoncia: control",
  "estado": "Programada",
  "id_paciente": 4,
  "id_doctor": 2,
  "id_centro": 2,
  "id_usuario_registra": 1,
  "creada_en": "2026-12-20T15:36:52",
  "actualizada_en": "2026-12-20T15:36:52",
  "detalle": {
    "doctor": {
      "nombre": "Jordi Ferrer",
      "especialidad": "Ortodòncia"
    },
    "paciente": {
      "nombre": "Pere Sánchez"
    },
    "centro": {
      "nombre": "OdontoCare Gràcia",
      "direccion": "Carrer Gran de Gràcia 45, 08012 Barcelona"
    }
  }
}
```

### 35. Médico: solo ve sus propias citas

- **Endpoint:** `GET http://localhost:5002/citas`
- **Rol:** medico
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "filtros_aplicados": {
    "id_doctor": 1
  },
  "elementos": [
    {
      "id_cita": 1,
      "fecha": "2026-12-21T10:00",
      "motivo": "Revisión general (carga inicial)",
      "estado": "Programada",
      "id_paciente": 1,
      "id_doctor": 1,
      "id_centro": 1,
      "id_usuario_registra": 1,
      "creada_en": "2026-12-20T15:36:14",
      "actualizada_en": "2026-12-20T15:36:14"
    },
    {
      "id_cita": 2,
      "fecha": "2026-12-27T09:00",
      "motivo": "Limpieza dental",
      "estado": "Programada",
      "id_paciente": 2,
      "id_doctor": 1,
      "id_centro": 1,
      "id_usuario_registra": 1,
      "creada_en": "2026-12-20T15:36:51",
      "actualizada_en": "2026-12-20T15:36:51"
    }
  ],
  "paginacion": {
    "pagina": 1,
    "por_pagina": 10,
    "total": 2,
    "paginas": 1
  }
}
```

### 36. Médico intenta filtrar por otro doctor

- **Endpoint:** `GET http://localhost:5002/citas?id_doctor=2`
- **Rol:** medico
- **Código esperado / obtenido:** 403 / 403 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 403,
  "mensaje": "Filtro no permitido para tu rol.",
  "detalles": {
    "no_permitidos": [
      "id_doctor"
    ],
    "permitidos": [
      "estado",
      "fecha"
    ]
  }
}
```

### 37. Secretaria: filtra por fecha

- **Endpoint:** `GET http://localhost:5002/citas?fecha=2026-12-27`
- **Rol:** secretaria
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "filtros_aplicados": {
    "fecha": "2026-12-27"
  },
  "elementos": [
    {
      "id_cita": 2,
      "fecha": "2026-12-27T09:00",
      "motivo": "Limpieza dental",
      "estado": "Programada",
      "id_paciente": 2,
      "id_doctor": 1,
      "id_centro": 1,
      "id_usuario_registra": 1,
      "creada_en": "2026-12-20T15:36:51",
      "actualizada_en": "2026-12-20T15:36:51"
    },
    {
      "id_cita": 3,
      "fecha": "2026-12-27T11:00",
      "motivo": "Me duele una muela",
      "estado": "Programada",
      "id_paciente": 1,
      "id_doctor": 2,
      "id_centro": 1,
      "id_usuario_registra": 7,
      "creada_en": "2026-12-20T15:36:52",
      "actualizada_en": "2026-12-20T15:36:52"
    }
  ],
  "paginacion": {
    "pagina": 1,
    "por_pagina": 10,
    "total": 2,
    "paginas": 1
  }
}
```

### 38. Secretaria intenta filtrar por doctor

- **Endpoint:** `GET http://localhost:5002/citas?id_doctor=1`
- **Rol:** secretaria
- **Código esperado / obtenido:** 403 / 403 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 403,
  "mensaje": "Filtro no permitido para tu rol.",
  "detalles": {
    "no_permitidos": [
      "id_doctor"
    ],
    "permitidos": [
      "fecha"
    ]
  }
}
```

### 39. Admin: filtra por doctor y estado

- **Endpoint:** `GET http://localhost:5002/citas?id_doctor=2&estado=Programada`
- **Rol:** admin
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "filtros_aplicados": {
    "id_doctor": 2,
    "estado": "Programada"
  },
  "elementos": [
    {
      "id_cita": 3,
      "fecha": "2026-12-27T11:00",
      "motivo": "Me duele una muela",
      "estado": "Programada",
      "id_paciente": 1,
      "id_doctor": 2,
      "id_centro": 1,
      "id_usuario_registra": 7,
      "creada_en": "2026-12-20T15:36:52",
      "actualizada_en": "2026-12-20T15:36:52"
    },
    {
      "id_cita": 4,
      "fecha": "2026-12-28T16:30",
      "motivo": "Ortodoncia: control",
      "estado": "Programada",
      "id_paciente": 4,
      "id_doctor": 2,
      "id_centro": 2,
      "id_usuario_registra": 1,
      "creada_en": "2026-12-20T15:36:52",
      "actualizada_en": "2026-12-20T15:36:52"
    }
  ],
  "paginacion": {
    "pagina": 1,
    "por_pagina": 10,
    "total": 2,
    "paginas": 1
  }
}
```

### 40. Admin: filtra por centro, paciente y fecha

- **Endpoint:** `GET http://localhost:5002/citas?id_centro=2&id_paciente=4&fecha=2026-12-28`
- **Rol:** admin
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "filtros_aplicados": {
    "id_centro": 2,
    "id_paciente": 4,
    "fecha": "2026-12-28"
  },
  "elementos": [
    {
      "id_cita": 4,
      "fecha": "2026-12-28T16:30",
      "motivo": "Ortodoncia: control",
      "estado": "Programada",
      "id_paciente": 4,
      "id_doctor": 2,
      "id_centro": 2,
      "id_usuario_registra": 1,
      "creada_en": "2026-12-20T15:36:52",
      "actualizada_en": "2026-12-20T15:36:52"
    }
  ],
  "paginacion": {
    "pagina": 1,
    "por_pagina": 10,
    "total": 1,
    "paginas": 1
  }
}
```

### 41. Paciente: ve sus citas

- **Endpoint:** `GET http://localhost:5002/citas`
- **Rol:** paciente
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "filtros_aplicados": {
    "id_paciente": 1
  },
  "elementos": [
    {
      "id_cita": 1,
      "fecha": "2026-12-21T10:00",
      "motivo": "Revisión general (carga inicial)",
      "estado": "Programada",
      "id_paciente": 1,
      "id_doctor": 1,
      "id_centro": 1,
      "id_usuario_registra": 1,
      "creada_en": "2026-12-20T15:36:14",
      "actualizada_en": "2026-12-20T15:36:14"
    },
    {
      "id_cita": 3,
      "fecha": "2026-12-27T11:00",
      "motivo": "Me duele una muela",
      "estado": "Programada",
      "id_paciente": 1,
      "id_doctor": 2,
      "id_centro": 1,
      "id_usuario_registra": 7,
      "creada_en": "2026-12-20T15:36:52",
      "actualizada_en": "2026-12-20T15:36:52"
    }
  ],
  "paginacion": {
    "pagina": 1,
    "por_pagina": 10,
    "total": 2,
    "paginas": 1
  }
}
```

### 42. Paciente intenta ver una cita ajena

- **Endpoint:** `GET http://localhost:5002/citas/2`
- **Rol:** paciente
- **Código esperado / obtenido:** 403 / 403 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 403,
  "mensaje": "No puedes ver citas de otras personas."
}
```

### 43. Consultar una cita por ID (secretaria)

- **Endpoint:** `GET http://localhost:5002/citas/2`
- **Rol:** secretaria
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "id_cita": 2,
  "fecha": "2026-12-27T09:00",
  "motivo": "Limpieza dental",
  "estado": "Programada",
  "id_paciente": 2,
  "id_doctor": 1,
  "id_centro": 1,
  "id_usuario_registra": 1,
  "creada_en": "2026-12-20T15:36:51",
  "actualizada_en": "2026-12-20T15:36:51"
}
```

### 44. Reprogramar una cita (cambiar hora)

- **Endpoint:** `PATCH http://localhost:5002/citas/2`
- **Rol:** secretaria
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
{
  "fecha": "2026-12-27T09:30"
}
```

**Respuesta:**

```json
{
  "mensaje": "La cita 2 se ha actualizado.",
  "cita": {
    "id_cita": 2,
    "fecha": "2026-12-27T09:30",
    "motivo": "Limpieza dental",
    "estado": "Programada",
    "id_paciente": 2,
    "id_doctor": 1,
    "id_centro": 1,
    "id_usuario_registra": 1,
    "creada_en": "2026-12-20T15:36:51",
    "actualizada_en": "2026-12-20T15:36:52"
  }
}
```

### 45. Cancelar cita (secretaria)

- **Endpoint:** `PUT http://localhost:5002/citas/2`
- **Rol:** secretaria
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "mensaje": "La cita 2 se ha cancelado correctamente.",
  "cita": {
    "id_cita": 2,
    "fecha": "2026-12-27T09:30",
    "motivo": "Limpieza dental",
    "estado": "Cancelada",
    "id_paciente": 2,
    "id_doctor": 1,
    "id_centro": 1,
    "id_usuario_registra": 1,
    "creada_en": "2026-12-20T15:36:51",
    "actualizada_en": "2026-12-20T15:36:52"
  }
}
```

### 46. Cancelar una cita ya cancelada

- **Endpoint:** `PUT http://localhost:5002/citas/2`
- **Rol:** secretaria
- **Código esperado / obtenido:** 409 / 409 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 409,
  "mensaje": "La cita 2 ya estaba cancelada."
}
```

### 47. Cancelar una cita inexistente

- **Endpoint:** `PUT http://localhost:5002/citas/9999`
- **Rol:** admin
- **Código esperado / obtenido:** 404 / 404 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 404,
  "mensaje": "La cita 9999 no existe."
}
```

### 48. Un médico no puede cancelar citas

- **Endpoint:** `PUT http://localhost:5002/citas/3`
- **Rol:** medico
- **Código esperado / obtenido:** 403 / 403 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 403,
  "mensaje": "No tienes permiso para esta operación.",
  "detalles": {
    "rol": "medico",
    "roles_permitidos": [
      "secretaria",
      "admin"
    ]
  }
}
```

### 49. Eliminar una cita (admin)

- **Endpoint:** `DELETE http://localhost:5002/citas/3`
- **Rol:** admin
- **Código esperado / obtenido:** 200 / 200 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "mensaje": "La cita 3 se ha eliminado."
}
```

### 50. Ruta inexistente (error también en JSON)

- **Endpoint:** `GET http://localhost:5002/no-existe`
- **Rol:** admin
- **Código esperado / obtenido:** 404 / 404 ✅

**Entrada (JSON):**

```json
(sin cuerpo)
```

**Respuesta:**

```json
{
  "error": true,
  "codigo": 404,
  "mensaje": "The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again."
}
```
