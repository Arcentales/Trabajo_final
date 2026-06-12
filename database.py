import sqlite3
import datetime
import os

DB_PATH = 'yau_tramites.db'

def create_database():
    print("Initializing SQLite database...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 1. Tabla Ciudadano
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Ciudadano (
        id_ciudadano INTEGER PRIMARY KEY AUTOINCREMENT,
        dni TEXT UNIQUE NOT NULL,
        nombres TEXT NOT NULL,
        direccion TEXT,
        telefono TEXT,
        correo TEXT
    )
    ''')
    
    # 2. Tabla Area
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Area (
        id_area INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_area TEXT UNIQUE NOT NULL
    )
    ''')
    
    # 3. Tabla Tramite
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Tramite (
        id_tramite INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_expediente TEXT UNIQUE NOT NULL,
        id_ciudadano INTEGER NOT NULL,
        tipo_tramite TEXT NOT NULL,
        fecha_ingreso TEXT NOT NULL,
        estado TEXT NOT NULL,
        prioridad TEXT NOT NULL,
        id_area_responsable INTEGER NOT NULL,
        dias_transcurridos INTEGER DEFAULT 0,
        cantidad_derivaciones INTEGER DEFAULT 0,
        documentos_completos INTEGER DEFAULT 1,
        observaciones TEXT,
        fecha_finalizacion TEXT,
        satisfaccion_ciudadana INTEGER,
        FOREIGN KEY (id_ciudadano) REFERENCES Ciudadano (id_ciudadano),
        FOREIGN KEY (id_area_responsable) REFERENCES Area (id_area)
    )
    ''')
    
    # 4. Tabla Documento
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Documento (
        id_documento INTEGER PRIMARY KEY AUTOINCREMENT,
        id_tramite INTEGER NOT NULL,
        nombre_documento TEXT NOT NULL,
        fecha_carga TEXT NOT NULL,
        FOREIGN KEY (id_tramite) REFERENCES Tramite (id_tramite) ON DELETE CASCADE
    )
    ''')
    
    # 5. Tabla Notificacion
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Notificacion (
        id_notificacion INTEGER PRIMARY KEY AUTOINCREMENT,
        id_tramite INTEGER NOT NULL,
        mensaje TEXT NOT NULL,
        fecha_envio TEXT NOT NULL,
        tipo TEXT NOT NULL, -- Email, SMS, Alerta
        FOREIGN KEY (id_tramite) REFERENCES Tramite (id_tramite) ON DELETE CASCADE
    )
    ''')
    
    # 6. Tabla PrediccionML
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS PrediccionML (
        id_prediccion INTEGER PRIMARY KEY AUTOINCREMENT,
        id_tramite INTEGER UNIQUE NOT NULL,
        riesgo TEXT NOT NULL,
        fecha_prediccion TEXT NOT NULL,
        FOREIGN KEY (id_tramite) REFERENCES Tramite (id_tramite) ON DELETE CASCADE
    )
    ''')
    
    conn.commit()
    print("Database tables created successfully.")
    
    # Seed Initial Data
    # Seed Areas
    areas = [
        "Desarrollo Económico",
        "Obras",
        "Catastro",
        "Mesa de partes",
        "Atención al ciudadano"
    ]
    for area in areas:
        cursor.execute("INSERT OR IGNORE INTO Area (nombre_area) VALUES (?)", (area,))
    
    # Seed Citizens
    citizens = [
        ("45678912", "Juan Carlos Pérez Quispe", "Av. San Martín 450, Yau", "987654321", "juan.perez@email.com"),
        ("71234567", "María Elena Flores Mamani", "Calle Los Pinos 123, Yau", "956897412", "maria.flores@email.com"),
        ("09876543", "Luis Alberto Condori Ramos", "Jr. Bolognesi 789, Yau", "912345678", "luis.condori@email.com"),
        ("12345678", "Ana Lucía Huamán Flores", "Asoc. Las Mercedes Mz D Lote 4", "945612378", "ana.huaman@email.com"),
        ("48963215", "Pedro Augusto Castillo Díaz", "Calle Lima 321, Yau", "923456781", "pedro.castillo@email.com")
    ]
    for cit in citizens:
        cursor.execute('''
        INSERT OR IGNORE INTO Ciudadano (dni, nombres, direccion, telefono, correo) 
        VALUES (?, ?, ?, ?, ?)
        ''', cit)
        
    conn.commit()
    
    # Check if we should seed some initial tramites
    cursor.execute("SELECT COUNT(*) FROM Tramite")
    if cursor.fetchone()[0] == 0:
        print("Seeding sample tramites...")
        now = datetime.datetime.now().strftime("%Y-%m-%d")
        
        sample_tramites = [
            # DNI, Tipo, Area, Completo, Dias, Derivaciones, Prioridad, Estado, Codigo, FechaIngreso
            ("45678912", "Licencia de funcionamiento", "Desarrollo Económico", 1, 12, 1, "Alta", "En proceso", "EXP-2026-0001", "2026-06-01"),
            ("71234567", "Permiso de construcción", "Obras", 0, 20, 3, "Alta", "Observado", "EXP-2026-0002", "2026-05-23"),
            ("09876543", "Certificado de residencia", "Mesa de partes", 1, 2, 1, "Baja", "Finalizado", "EXP-2026-0003", "2026-06-10"),
            ("12345678", "Constancia de posesión", "Catastro", 1, 8, 2, "Media", "En revisión", "EXP-2026-0004", "2026-06-04"),
            ("48963215", "Reclamo ciudadano", "Atención al ciudadano", 1, 4, 1, "Media", "Finalizado", "EXP-2026-0005", "2026-06-08")
        ]
        
        for dni, tipo, area_name, comp, dias, deriv, prio, estado, code, f_ingreso in sample_tramites:
            # Get citizen id
            cursor.execute("SELECT id_ciudadano FROM Ciudadano WHERE dni=?", (dni,))
            cit_id = cursor.fetchone()[0]
            
            # Get area id
            cursor.execute("SELECT id_area FROM Area WHERE nombre_area=?", (area_name,))
            area_id = cursor.fetchone()[0]
            
            cursor.execute('''
            INSERT INTO Tramite (codigo_expediente, id_ciudadano, tipo_tramite, fecha_ingreso, estado, prioridad, id_area_responsable, dias_transcurridos, cantidad_derivaciones, documentos_completos)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (code, cit_id, tipo, f_ingreso, estado, prio, area_id, dias, deriv, comp))
            
            tramite_id = cursor.lastrowid
            
            # Seed document
            cursor.execute('''
            INSERT INTO Documento (id_tramite, nombre_documento, fecha_carga)
            VALUES (?, ?, ?)
            ''', (tramite_id, "Solicitud_Firmada.pdf", f_ingreso))
            
            # Seed prediction (simulated)
            riesgo = "Alto" if dias > 10 or comp == 0 else ("Bajo" if dias < 5 else "Medio")
            cursor.execute('''
            INSERT INTO PrediccionML (id_tramite, riesgo, fecha_prediccion)
            VALUES (?, ?, ?)
            ''', (tramite_id, riesgo, f_ingreso))
            
            # Seed notifications
            cursor.execute('''
            INSERT INTO Notificacion (id_tramite, mensaje, fecha_envio, tipo)
            VALUES (?, ?, ?, ?)
            ''', (tramite_id, f"Su trámite {code} ha sido registrado en {area_name}.", f_ingreso, "SMS"))
            
            if estado == "Observado":
                cursor.execute('''
                INSERT INTO Notificacion (id_tramite, mensaje, fecha_envio, tipo)
                VALUES (?, ?, ?, ?)
                ''', (tramite_id, f"El trámite {code} se encuentra observado por falta de documentos.", f_ingreso, "Email"))
                
        conn.commit()
        print("Sample tramites seeded.")
        
    conn.close()

if __name__ == "__main__":
    create_database()
