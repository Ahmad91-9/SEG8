import pymysql

def get_connection():
    return pymysql.connect(
        host="AhmadHassan2312.mysql.pythonanywhere-services.com",
        user="AhmadHassan2312",
        password="ahmadasadmin",
        database="AhmadHassan2312$myuniems",
        cursorclass=pymysql.cursors.DictCursor
    )

