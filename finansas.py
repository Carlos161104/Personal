from telegram import Update
from telegram.ext import (Application,
CommandHandler, MessageHandler, filters, ContextTypes)

from dotenv import load_dotenv
import os 
import sqlite3
import datetime

load_dotenv()

async def start(update: Update, context: ContextTypes):
    await update.message.reply_text('Que rollo?, que vamos  a hacer ahora? (usa el comando /help para obtener ayuda)')

async def help(update: Update, context: ContextTypes):
    await update.message.reply_text('Puedes: irte a chingar a tu madre \n1. /help para obtener ayuda\n2. /ingreso para sumar a presupuesto\n3. /gasto para restar a presupuesto\n4. /presupuesto para ver el presupuesto restante\n5. /reporte para ver el reporte de ingresos y gastos')

async def ingreso(update: Update, context: ContextTypes):
    text = context.args[0]
    
    
    try:
        destination, amount = text.split(',')
        amount = float(amount)
        
        print(destination, amount)
        
        conn = sqlite3.connect('finansas.db')
        ex = conn.cursor()
        
        
        ex.execute('select * from balance where name = ?', (destination,))
        if ex.fetchone() is None:
            await update.message.reply_text('Destino no encontrado. Por favor, ingresa un destino válido: NU, BBVA o Efectivo.')  # pylint: disable=line-too-long
            return
        ex.execute('update balance set amount = amount + ?, date = ? where name = ?', (amount, datetime.date.today(), destination))
        conn.commit()
        await update.message.reply_text(f'Ingreso registrado: {destination} - {amount}')
        conn.close() 
    except ValueError:
        await update.message.reply_text('Formato incorrecto. Por favor, ingresa el destino y el monto del ingreso en el siguiente formato: destino,monto')  # pylint: disable=line-too-long

def database(conn, ex):
    data = [
        'create table if not exists balance(id integer primary key, name text, amount real, date text)',
        'create table if not exists category(id integer primary key, name text)',
        'create table if not exists bills(id integer primary key, amount real, date text, category_id integer, balance_id integer)',
    ]  
    
    for query in data:
        ex.execute(query)
        
    ex.execute('select * from balance')
    
    if len(ex.fetchall()) == 0:
        balance = [
            ('NU', 0, '2024-06-01'),
            ('BBVA', 0, '2024-06-01'),
            ('Efectivo', 0, '2024-06-01'),
        ]
        ex.executemany('insert into balance(name, amount, date) values(?, ?, ?)', balance)
        
        ex.executemany('insert into category(name) values(?)', [('Comida',), ('Recreacion', ), ('Transporte',), ('Salidita',), ('Otros',)])
    conn.commit()
    conn.close()

if __name__ == '__main__':
    
    conn = sqlite3.connect('finansas.db')
    ex = conn.cursor()
    database(conn, ex)

    app = Application.builder().token("8354187625:AAE9ojFj90RIE8W95QcTMPt9D5E2QXRZfV8").build()

    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('help', help))
    app.add_handler(CommandHandler('ingreso', ingreso))
    #app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_chat))

    app.run_polling()