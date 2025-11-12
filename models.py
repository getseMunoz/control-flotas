from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Vehiculo(db.Model):
    __tablename__ = 'vehiculos'
    id = db.Column(db.Integer, primary_key=True)
    placas = db.Column(db.String(10), unique=True, nullable=False)
    modelo = db.Column(db.String(50), nullable=False)
    conductor_asignado = db.Column(db.String(100))

    viajes = db.relationship('Viaje', backref='vehiculo', lazy=True)
    mantenimientos = db.relationship('Mantenimiento', backref='vehiculo', lazy=True)

    def to_dict(self):
        """Serializa el objeto a un diccionario."""
        return {
            'id': self.id,
            'placas': self.placas,
            'modelo': self.modelo,
            'conductor_asignado': self.conductor_asignado
        }

class Viaje(db.Model):
    __tablename__ = 'viajes'
    id = db.Column(db.Integer, primary_key=True)
    vehiculo_id = db.Column(db.Integer, db.ForeignKey('vehiculos.id'), nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    destino = db.Column(db.String(100), nullable=False)
    km_inicial = db.Column(db.Float, nullable=False)
    km_final = db.Column(db.Float, nullable=False)
    combustible_usado = db.Column(db.Float)

    def to_dict(self):
        """Serializa el objeto a un diccionario."""
        return {
            'id': self.id,
            'vehiculo_id': self.vehiculo_id,
            'placas_vehiculo': self.vehiculo.placas if self.vehiculo else 'N/A',
            'fecha': self.fecha.isoformat(),
            'destino': self.destino,
            'km_inicial': self.km_inicial,
            'km_final': self.km_final,
            'km_recorridos': self.km_final - self.km_inicial,
            'combustible_usado': self.combustible_usado
        }

class Mantenimiento(db.Model):
    __tablename__ = 'mantenimientos'
    id = db.Column(db.Integer, primary_key=True)
    vehiculo_id = db.Column(db.Integer, db.ForeignKey('vehiculos.id'), nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    tipo = db.Column(db.String(100), nullable=False)
    costo = db.Column(db.Float, nullable=False)
    observaciones = db.Column(db.Text)

    def to_dict(self):
        """Serializa el objeto a un diccionario."""
        return {
            'id': self.id,
            'vehiculo_id': self.vehiculo_id,
            'placas_vehiculo': self.vehiculo.placas if self.vehiculo else 'N/A',
            'fecha': self.fecha.isoformat(),
            'tipo': self.tipo,
            'costo': self.costo,
            'observaciones': self.observaciones
        }