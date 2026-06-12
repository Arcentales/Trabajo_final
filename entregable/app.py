import os
import sqlite3
import json
import datetime
import pickle
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify

app = Flask(__name__)
app.secret_key = 'yau_secret_key_for_flash_messages'
DB_PATH = 'yau_tramites.db'
MODEL_PATH = 'model.pkl'

# Helper to connect to SQLite
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# Helper to load ML model
def load_ml_model():
    if os.path.exists(MODEL_PATH):
        try:
            with open(MODEL_PATH, 'rb') as f:
                return pickle.load(f)
        except Exception as e:
            print(f"Error loading model: {e}")
            return None
    return None

# Global model instance
ml_pipeline = load_ml_model()

# Helper to run inference
def predict_riesgo_y_prioridad(tipo_tramite, area_name, cantidad_docs, docs_completos, dias_trans, derivaciones, carga_laboral, hist_retrasos):
    if ml_pipeline is None:
        # Fallback heuristic if model is not loaded
        score = 0
        if docs_completos == 0: score += 3
        if dias_trans > 15: score += 4
        elif dias_trans > 8: score += 2
        if derivaciones >= 3: score += 2
        if carga_laboral > 80: score += 3
        if hist_retrasos == 1: score += 2
        
        if score >= 10:
            riesgo = 'Alto'
        elif score >= 5:
            riesgo = 'Medio'
        else:
            riesgo = 'Bajo'
    else:
        # Create input dataframe
        input_data = pd.DataFrame([{
            'tipo_tramite': tipo_tramite,
            'area_responsable': area_name,
            'cantidad_documentos': cantidad_docs,
            'documentos_completos': docs_completos,
            'dias_transcurridos': dias_trans,
            'cantidad_derivaciones': derivaciones,
            'carga_laboral_area': carga_laboral,
            'historial_retrasos': hist_retrasos
        }])
        try:
            riesgo = ml_pipeline.predict(input_data)[0]
        except Exception as e:
            print(f"Prediction error: {e}")
            # Fallback
            riesgo = 'Medio'
            
    # Priority mapping
    prioridad = 'Alta' if riesgo == 'Alto' else ('Media' if riesgo == 'Medio' else 'Baja')
    return riesgo, prioridad

@app.route('/')
def dashboard():
    conn = get_db_connection()
    
    # General stats
    total_ciudadanos = conn.execute("SELECT COUNT(*) FROM Ciudadano").fetchone()[0]
    total_tramites = conn.execute("SELECT COUNT(*) FROM Tramite").fetchone()[0]
    
    # Active tramites
    active_tramites = conn.execute(
        "SELECT COUNT(*) FROM Tramite WHERE estado NOT IN ('Aprobado', 'Rechazado', 'Finalizado')"
    ).fetchone()[0]
    
    # Completed tramites
    completed_tramites = conn.execute(
        "SELECT COUNT(*) FROM Tramite WHERE estado IN ('Aprobado', 'Rechazado', 'Finalizado')"
    ).fetchone()[0]
    
    # Delayed tramites (dias_transcurridos > 15 and active)
    delayed_tramites = conn.execute(
        "SELECT COUNT(*) FROM Tramite WHERE dias_transcurridos > 15 AND estado NOT IN ('Aprobado', 'Rechazado', 'Finalizado')"
    ).fetchone()[0]
    
    # Average satisfaction
    avg_sat = conn.execute(
        "SELECT AVG(satisfaccion_ciudadana) FROM Tramite WHERE satisfaccion_ciudadana IS NOT NULL"
    ).fetchone()[0]
    avg_sat = round(avg_sat, 1) if avg_sat else 0.0
    
    # Average processing days
    avg_days = conn.execute(
        "SELECT AVG(dias_transcurridos) FROM Tramite WHERE estado IN ('Aprobado', 'Rechazado', 'Finalizado')"
    ).fetchone()[0]
    avg_days = round(avg_days, 1) if avg_days else 0.0
    
    # Workload by Area (for Chart.js)
    area_workload = conn.execute('''
        SELECT a.nombre_area, COUNT(t.id_tramite) as total
        FROM Area a
        LEFT JOIN Tramite t ON a.id_area = t.id_area_responsable AND t.estado NOT IN ('Aprobado', 'Rechazado', 'Finalizado')
        GROUP BY a.id_area
    ''').fetchall()
    
    area_labels = [row['nombre_area'] for row in area_workload]
    area_totals = [row['total'] for row in area_workload]
    
    # Risk Distribution
    risk_distribution = conn.execute('''
        SELECT p.riesgo, COUNT(t.id_tramite) as total
        FROM PrediccionML p
        JOIN Tramite t ON p.id_tramite = t.id_tramite
        WHERE t.estado NOT IN ('Aprobado', 'Rechazado', 'Finalizado')
        GROUP BY p.riesgo
    ''').fetchall()
    
    risk_map = {'Bajo': 0, 'Medio': 0, 'Alto': 0}
    for row in risk_distribution:
        risk_map[row['riesgo']] = row['total']
        
    # Status Distribution
    status_distribution = conn.execute('''
        SELECT estado, COUNT(*) as total
        FROM Tramite
        GROUP BY estado
    ''').fetchall()
    
    status_labels = [row['estado'] for row in status_distribution]
    status_totals = [row['total'] for row in status_distribution]
    
    # Load ML metrics
    ml_metrics = None
    if os.path.exists('metrics.json'):
        with open('metrics.json', 'r') as f:
            ml_metrics = json.load(f)
            
    # List critical delayed files
    critical_tramites = conn.execute('''
        SELECT t.id_tramite, t.codigo_expediente, c.nombres as ciudadano, t.tipo_tramite, t.estado, t.prioridad, p.riesgo, t.dias_transcurridos, a.nombre_area
        FROM Tramite t
        JOIN Ciudadano c ON t.id_ciudadano = c.id_ciudadano
        JOIN Area a ON t.id_area_responsable = a.id_area
        LEFT JOIN PrediccionML p ON t.id_tramite = p.id_tramite
        WHERE t.estado NOT IN ('Aprobado', 'Rechazado', 'Finalizado') AND (p.riesgo = 'Alto' OR t.prioridad = 'Alta' OR t.dias_transcurridos > 15)
        ORDER BY t.dias_transcurridos DESC, t.prioridad DESC
        LIMIT 5
    ''').fetchall()
    
    conn.close()
    
    return render_template(
        'dashboard.html',
        total_ciudadanos=total_ciudadanos,
        total_tramites=total_tramites,
        active_tramites=active_tramites,
        completed_tramites=completed_tramites,
        delayed_tramites=delayed_tramites,
        avg_sat=avg_sat,
        avg_days=avg_days,
        area_labels=area_labels,
        area_totals=area_totals,
        risk_labels=list(risk_map.keys()),
        risk_totals=list(risk_map.values()),
        status_labels=status_labels,
        status_totals=status_totals,
        ml_metrics=ml_metrics,
        critical_tramites=critical_tramites
    )

@app.route('/ciudadanos', methods=['GET', 'POST'])
def ciudadanos():
    conn = get_db_connection()
    search_query = request.args.get('search', '')
    
    if request.method == 'POST':
        dni = request.form['dni']
        nombres = request.form['nombres']
        direccion = request.form['direccion']
        telefono = request.form['telefono']
        correo = request.form['correo']
        
        if len(dni) != 8 or not dni.isdigit():
            flash('El DNI debe tener 8 dígitos numéricos.', 'danger')
            return redirect(url_for('ciudadanos'))
            
        try:
            conn.execute('''
                INSERT INTO Ciudadano (dni, nombres, direccion, telefono, correo)
                VALUES (?, ?, ?, ?, ?)
            ''', (dni, nombres, direccion, telefono, correo))
            conn.commit()
            flash('Ciudadano registrado con éxito.', 'success')
        except sqlite3.IntegrityError:
            flash('Error: El DNI ya se encuentra registrado.', 'danger')
            
        return redirect(url_for('ciudadanos'))
        
    if search_query:
        ciudadanos_list = conn.execute(
            "SELECT * FROM Ciudadano WHERE dni LIKE ? OR nombres LIKE ? ORDER BY nombres ASC",
            (f'%{search_query}%', f'%{search_query}%')
        ).fetchall()
    else:
        ciudadanos_list = conn.execute("SELECT * FROM Ciudadano ORDER BY nombres ASC").fetchall()
        
    conn.close()
    return render_template('ciudadanos.html', ciudadanos=ciudadanos_list, search=search_query)

@app.route('/ciudadanos/<int:id_ciudadano>')
def ciudadano_detalle(id_ciudadano):
    conn = get_db_connection()
    ciudadano = conn.execute("SELECT * FROM Ciudadano WHERE id_ciudadano=?", (id_ciudadano,)).fetchone()
    
    if not ciudadano:
        flash('Ciudadano no encontrado.', 'danger')
        conn.close()
        return redirect(url_for('ciudadanos'))
        
    tramites = conn.execute('''
        SELECT t.*, a.nombre_area, p.riesgo
        FROM Tramite t
        JOIN Area a ON t.id_area_responsable = a.id_area
        LEFT JOIN PrediccionML p ON t.id_tramite = p.id_tramite
        WHERE t.id_ciudadano = ?
        ORDER BY t.fecha_ingreso DESC
    ''', (id_ciudadano,)).fetchall()
    
    conn.close()
    return render_template('ciudadano_detalle.html', ciudadano=ciudadano, tramites=tramites)

@app.route('/tramites', methods=['GET'])
def tramites():
    conn = get_db_connection()
    tramites_list = conn.execute('''
        SELECT t.*, c.nombres as ciudadano, c.dni as ciudadano_dni, a.nombre_area, p.riesgo
        FROM Tramite t
        JOIN Ciudadano c ON t.id_ciudadano = c.id_ciudadano
        JOIN Area a ON t.id_area_responsable = a.id_area
        LEFT JOIN PrediccionML p ON t.id_tramite = p.id_tramite
        ORDER BY t.fecha_ingreso DESC
    ''').fetchall()
    conn.close()
    return render_template('tramites.html', tramites=tramites_list)

@app.route('/tramites/registro', methods=['GET', 'POST'])
def registro_tramite():
    conn = get_db_connection()
    
    tipos_tramite = [
        'Licencia de funcionamiento',
        'Permiso de construcción',
        'Constancia de posesión',
        'Certificado de residencia',
        'Reclamo ciudadano',
        'Solicitud de acceso a información'
    ]
    
    areas = conn.execute("SELECT * FROM Area").fetchall()
    
    if request.method == 'POST':
        dni = request.form['dni']
        tipo_tramite = request.form['tipo_tramite']
        area_id = int(request.form['area_id'])
        doc_nombres = request.form.getlist('doc_nombre')
        docs_completos = 1 if request.form.get('docs_completos') else 0
        
        # Verify citizen DNI exists
        ciudadano = conn.execute("SELECT * FROM Ciudadano WHERE dni=?", (dni,)).fetchone()
        if not ciudadano:
            flash(f'El ciudadano con DNI {dni} no está registrado. Por favor, regístrelo primero.', 'warning')
            conn.close()
            # redirect to ciudadanos with dni prefilled
            return redirect(url_for('ciudadanos', search=dni))
            
        # Get area name
        area = conn.execute("SELECT * FROM Area WHERE id_area=?", (area_id,)).fetchone()
        area_name = area['nombre_area']
        
        # Calculate Carga Laboral of the area
        carga_laboral = conn.execute('''
            SELECT COUNT(*) FROM Tramite 
            WHERE id_area_responsable = ? AND estado NOT IN ('Aprobado', 'Rechazado', 'Finalizado')
        ''', (area_id,)).fetchone()[0]
        
        # Calculate Historial de Retrasos of this citizen
        hist_retrasos_count = conn.execute('''
            SELECT COUNT(*) 
            FROM Tramite t
            JOIN PrediccionML p ON t.id_tramite = p.id_tramite
            WHERE t.id_ciudadano = ? AND (p.riesgo = 'Alto' OR t.estado = 'Observado' OR t.dias_transcurridos > 15)
        ''', (ciudadano['id_ciudadano'],)).fetchone()[0]
        hist_retrasos = 1 if hist_retrasos_count > 0 else 0
        
        # Document count
        cantidad_docs = len(doc_nombres) if doc_nombres else 1
        
        # ML Inference
        riesgo, prioridad = predict_riesgo_y_prioridad(
            tipo_tramite=tipo_tramite,
            area_name=area_name,
            cantidad_docs=cantidad_docs,
            docs_completos=docs_completos,
            dias_trans=0,
            derivaciones=1,
            carga_laboral=carga_laboral,
            hist_retrasos=hist_retrasos
        )
        
        # Generate EXP Code
        year = datetime.datetime.now().year
        last_id = conn.execute("SELECT MAX(id_tramite) FROM Tramite").fetchone()[0]
        next_seq = (last_id or 0) + 1
        codigo_exp = f"EXP-{year}-{next_seq:04d}"
        
        fecha_ingreso = datetime.datetime.now().strftime("%Y-%m-%d")
        
        try:
            # Insert Tramite
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO Tramite (codigo_expediente, id_ciudadano, tipo_tramite, fecha_ingreso, estado, prioridad, id_area_responsable, dias_transcurridos, cantidad_derivaciones, documentos_completos)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (codigo_exp, ciudadano['id_ciudadano'], tipo_tramite, fecha_ingreso, 'Registrado', prioridad, area_id, 0, 1, docs_completos))
            
            tramite_id = cursor.lastrowid
            
            # Insert ML Prediction
            cursor.execute('''
                INSERT INTO PrediccionML (id_tramite, riesgo, fecha_prediccion)
                VALUES (?, ?, ?)
            ''', (tramite_id, riesgo, fecha_ingreso))
            
            # Insert Documents
            if doc_nombres:
                for doc_name in doc_nombres:
                    if doc_name.strip():
                        cursor.execute('''
                            INSERT INTO Documento (id_tramite, nombre_documento, fecha_carga)
                            VALUES (?, ?, ?)
                        ''', (tramite_id, doc_name.strip(), fecha_ingreso))
            else:
                cursor.execute('''
                    INSERT INTO Documento (id_tramite, nombre_documento, fecha_carga)
                    VALUES (?, ?, ?)
                ''', (tramite_id, "Formulario_Solicitud.pdf", fecha_ingreso))
                
            # Create Notification
            msg = f"Expediente {codigo_exp} registrado exitosamente. Prioridad: {prioridad}. Riesgo de demora: {riesgo}."
            cursor.execute('''
                INSERT INTO Notificacion (id_tramite, mensaje, fecha_envio, tipo)
                VALUES (?, ?, ?, 'Alerta')
            ''', (tramite_id, msg, fecha_ingreso))
            
            # Simulate citizen notification (SMS)
            sms_msg = f"MuniYau Info: Su tramite {codigo_exp} fue registrado. Area: {area_name}. Estado: Registrado."
            cursor.execute('''
                INSERT INTO Notificacion (id_tramite, mensaje, fecha_envio, tipo)
                VALUES (?, ?, ?, 'SMS')
            ''', (tramite_id, sms_msg, fecha_ingreso))
            
            # If documents are incomplete, trigger alert/email
            if docs_completos == 0:
                alert_msg = f"Estimado {ciudadano['nombres']}, se ha detectado que su tramite {codigo_exp} tiene documentos incompletos. Favor de subsanar a la brevedad."
                cursor.execute('''
                    INSERT INTO Notificacion (id_tramite, mensaje, fecha_envio, tipo)
                    VALUES (?, ?, ?, 'Email')
                ''', (tramite_id, alert_msg, fecha_ingreso))
                
            conn.commit()
            flash(f'Trámite {codigo_exp} registrado con éxito. Riesgo estimado: {riesgo}. Prioridad: {prioridad}.', 'success')
            
        except Exception as e:
            conn.rollback()
            flash(f'Error al registrar trámite: {e}', 'danger')
            
        conn.close()
        return redirect(url_for('tramites'))
        
    conn.close()
    return render_template('tramite_registro.html', areas=areas, tipos_tramite=tipos_tramite)

@app.route('/atencion', methods=['GET', 'POST'])
def atencion():
    conn = get_db_connection()
    areas = conn.execute("SELECT * FROM Area").fetchall()
    
    selected_area_id = request.args.get('area_id', '')
    if selected_area_id:
        selected_area_id = int(selected_area_id)
        
    tramites_area = []
    if selected_area_id:
        tramites_area = conn.execute('''
            SELECT t.*, c.nombres as ciudadano, c.dni as ciudadano_dni, p.riesgo
            FROM Tramite t
            JOIN Ciudadano c ON t.id_ciudadano = c.id_ciudadano
            LEFT JOIN PrediccionML p ON t.id_tramite = p.id_tramite
            WHERE t.id_area_responsable = ? AND t.estado NOT IN ('Aprobado', 'Rechazado', 'Finalizado')
            ORDER BY t.prioridad DESC, t.dias_transcurridos DESC
        ''', (selected_area_id,)).fetchall()
        
    if request.method == 'POST':
        tramite_id = int(request.form['tramite_id'])
        nuevo_estado = request.form['estado']
        observaciones = request.form['observaciones']
        area_derivacion_id = request.form.get('area_derivacion_id')
        satisfaccion = request.form.get('satisfaccion')
        
        # Get current tramite info
        t_info = conn.execute('''
            SELECT t.*, c.nombres, c.correo, c.telefono 
            FROM Tramite t 
            JOIN Ciudadano c ON t.id_ciudadano = c.id_ciudadano 
            WHERE t.id_tramite=?
        ''', (tramite_id,)).fetchone()
        
        if not t_info:
            flash('Trámite no encontrado.', 'danger')
            conn.close()
            return redirect(url_for('atencion', area_id=selected_area_id))
            
        now_str = datetime.datetime.now().strftime("%Y-%m-%d")
        
        try:
            if nuevo_estado == 'Derivado' and area_derivacion_id:
                area_derivacion_id = int(area_derivacion_id)
                # Increment derivations and change area
                conn.execute('''
                    UPDATE Tramite 
                    SET estado = ?, observaciones = ?, id_area_responsable = ?, cantidad_derivaciones = cantidad_derivaciones + 1
                    WHERE id_tramite = ?
                ''', (nuevo_estado, observaciones, area_derivacion_id, tramite_id))
                
                # Notification
                new_area = conn.execute("SELECT nombre_area FROM Area WHERE id_area=?", (area_derivacion_id,)).fetchone()
                msg = f"Su trámite {t_info['codigo_expediente']} ha sido derivado al área de {new_area['nombre_area']}."
                conn.execute("INSERT INTO Notificacion (id_tramite, mensaje, fecha_envio, tipo) VALUES (?, ?, ?, 'Email')", (tramite_id, msg, now_str))
                
            elif nuevo_estado == 'Finalizado':
                sat_val = int(satisfaccion) if satisfaccion else 5
                conn.execute('''
                    UPDATE Tramite 
                    SET estado = ?, observaciones = ?, fecha_finalizacion = ?, satisfaccion_ciudadana = ?
                    WHERE id_tramite = ?
                ''', (nuevo_estado, observaciones, now_str, sat_val, tramite_id))
                
                # Notification
                msg = f"MuniYau: Su trámite {t_info['codigo_expediente']} ha finalizado. Por favor, califique nuestro servicio. ¡Muchas gracias!"
                conn.execute("INSERT INTO Notificacion (id_tramite, mensaje, fecha_envio, tipo) VALUES (?, ?, ?, 'SMS')", (tramite_id, msg, now_str))
                
            elif nuevo_estado in ['Aprobado', 'Rechazado']:
                conn.execute('''
                    UPDATE Tramite 
                    SET estado = ?, observaciones = ?, fecha_finalizacion = ?
                    WHERE id_tramite = ?
                ''', (nuevo_estado, observaciones, now_str, tramite_id))
                
                msg = f"Su trámite {t_info['codigo_expediente']} ha sido {nuevo_estado.upper()}. Observaciones: {observaciones}."
                conn.execute("INSERT INTO Notificacion (id_tramite, mensaje, fecha_envio, tipo) VALUES (?, ?, ?, 'Email')", (tramite_id, msg, now_str))
                
            else:
                conn.execute('''
                    UPDATE Tramite 
                    SET estado = ?, observaciones = ?
                    WHERE id_tramite = ?
                ''', (nuevo_estado, observaciones, tramite_id))
                
                msg = f"Su trámite {t_info['codigo_expediente']} cambió de estado a '{nuevo_estado}'."
                conn.execute("INSERT INTO Notificacion (id_tramite, mensaje, fecha_envio, tipo) VALUES (?, ?, ?, 'Alerta')", (tramite_id, msg, now_str))
                
            conn.commit()
            flash(f'Estado del trámite {t_info["codigo_expediente"]} actualizado con éxito.', 'success')
            
        except Exception as e:
            conn.rollback()
            flash(f'Error al actualizar trámite: {e}', 'danger')
            
        conn.close()
        return redirect(url_for('atencion', area_id=selected_area_id))
        
    conn.close()
    return render_template('atencion.html', areas=areas, selected_area_id=selected_area_id, tramites=tramites_area)

@app.route('/tracking')
def tracking():
    conn = get_db_connection()
    query = request.args.get('query', '').strip()
    
    tramite = None
    notificaciones = []
    
    if query:
        # Search by code or citizen DNI
        tramite = conn.execute('''
            SELECT t.*, c.nombres as ciudadano, c.dni as ciudadano_dni, c.direccion, c.telefono, c.correo, a.nombre_area, p.riesgo
            FROM Tramite t
            JOIN Ciudadano c ON t.id_ciudadano = c.id_ciudadano
            JOIN Area a ON t.id_area_responsable = a.id_area
            LEFT JOIN PrediccionML p ON t.id_tramite = p.id_tramite
            WHERE t.codigo_expediente = ? OR c.dni = ?
            ORDER BY t.fecha_ingreso DESC
            LIMIT 1
        ''', (query, query)).fetchone()
        
        if tramite:
            notificaciones = conn.execute('''
                SELECT * FROM Notificacion 
                WHERE id_tramite = ? 
                ORDER BY fecha_envio DESC, id_notificacion DESC
            ''', (tramite['id_tramite'],)).fetchall()
        else:
            flash('No se encontró ningún trámite con ese código de expediente o DNI de ciudadano.', 'warning')
            
    conn.close()
    return render_template('ciudadano_tracking.html', query=query, tramite=tramite, notificaciones=notificaciones)

@app.route('/notificaciones')
def notificaciones():
    conn = get_db_connection()
    notificaciones_list = conn.execute('''
        SELECT n.*, t.codigo_expediente, c.nombres as ciudadano
        FROM Notificacion n
        JOIN Tramite t ON n.id_tramite = t.id_tramite
        JOIN Ciudadano c ON t.id_ciudadano = c.id_ciudadano
        ORDER BY n.fecha_envio DESC, n.id_notificacion DESC
        LIMIT 50
    ''').fetchall()
    conn.close()
    return render_template('notificaciones.html', notificaciones=notificaciones_list)

# Route to simulate day passing for demo purposes (increments days_transcurridos)
@app.route('/simular_tiempo', methods=['POST'])
def simular_tiempo():
    conn = get_db_connection()
    try:
        # Increment days transcurridos for all active tramites
        conn.execute('''
            UPDATE Tramite 
            SET dias_transcurridos = dias_transcurridos + 1
            WHERE estado NOT IN ('Aprobado', 'Rechazado', 'Finalizado')
        ''')
        
        # After incrementing days, re-run ML model predictions to update risk dynamically!
        active_tramites = conn.execute('''
            SELECT t.*, a.nombre_area, c.id_ciudadano
            FROM Tramite t
            JOIN Area a ON t.id_area_responsable = a.id_area
            JOIN Ciudadano c ON t.id_ciudadano = c.id_ciudadano
            WHERE t.estado NOT IN ('Aprobado', 'Rechazado', 'Finalizado')
        ''').fetchall()
        
        for t in active_tramites:
            # Query Carga Laboral
            carga = conn.execute('''
                SELECT COUNT(*) FROM Tramite 
                WHERE id_area_responsable = ? AND estado NOT IN ('Aprobado', 'Rechazado', 'Finalizado')
            ''', (t['id_area_responsable'],)).fetchone()[0]
            
            # Query Historial
            hist = conn.execute('''
                SELECT COUNT(*) 
                FROM Tramite tr
                JOIN PrediccionML pr ON tr.id_tramite = pr.id_tramite
                WHERE tr.id_ciudadano = ? AND (pr.riesgo = 'Alto' OR tr.estado = 'Observado' OR tr.dias_transcurridos > 15)
            ''', (t['id_ciudadano'],)).fetchone()[0]
            hist_bin = 1 if hist > 0 else 0
            
            # Query Docs
            docs_count = conn.execute("SELECT COUNT(*) FROM Documento WHERE id_tramite=?", (t['id_tramite'],)).fetchone()[0]
            
            riesgo, prioridad = predict_riesgo_y_prioridad(
                tipo_tramite=t['tipo_tramite'],
                area_name=t['nombre_area'],
                cantidad_docs=docs_count,
                docs_completos=t['documentos_completos'],
                dias_trans=t['dias_transcurridos'],
                derivaciones=t['cantidad_derivaciones'],
                carga_laboral=carga,
                hist_retrasos=hist_bin
            )
            
            # Update prediction and priority
            conn.execute('''
                UPDATE PrediccionML
                SET riesgo = ?, fecha_prediccion = ?
                WHERE id_tramite = ?
            ''', (riesgo, datetime.datetime.now().strftime("%Y-%m-%d"), t['id_tramite']))
            
            conn.execute('''
                UPDATE Tramite
                SET prioridad = ?
                WHERE id_tramite = ?
            ''', (prioridad, t['id_tramite']))
            
        conn.commit()
        flash('Se simuló el paso del tiempo (+1 día). Las predicciones de riesgo y las prioridades de los trámites activos han sido recalculadas por el modelo de IA.', 'info')
    except Exception as e:
        conn.rollback()
        flash(f'Error al simular paso del tiempo: {e}', 'danger')
        
    conn.close()
    # Redirect back to where user came from
    return redirect(request.referrer or url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
