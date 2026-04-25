from flask import Flask, render_template, request, redirect
import mysql.connector

app = Flask(__name__)

def connection():
    try:
        watchlistvar=mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="watchlist"
        )
        if watchlistvar.is_connected():#used this to test if i can connect firs
            print("you connected twin \n")
            return watchlistvar

    except mysql.connector.Error as err: #used this to test if i can connect firs
        print("you not connected twin \n")
        return None

@app.route("/")
def read():
    watchlistvar=connection()
    do_stuff=watchlistvar.cursor()

    status_fil=request.args.get("status", "")
    index_fil=request.args.get("indexing", "")

    query="""
        SELECT m.paper_id, m.title, m.status, j.journal_name, j.indexing, m.submission_date
        FROM manuscripts m
        JOIN journals j ON m.journal_id=j.journal_id
        WHERE 1=1
    """

    parmesan = [] 

    if status_fil:
        query+=" AND m.status=%s"
        parmesan.append(status_fil)
    if index_fil:
        query+=" AND j.indexing=%s"
        parmesan.append(index_fil)


    do_stuff.execute(query, parmesan)
    papersvar=do_stuff.fetchall()
    do_stuff.close()
    watchlistvar.close()
    return render_template("read.html", papersvar=papersvar, status_fil=status_fil, index_fil=index_fil)
    

@app.route("/create", methods=["GET", "POST"])
def create():
    watchlistvar=connection()
    do_stuff=watchlistvar.cursor()

    if request.method=="POST":

        try:
            # dis where you input the journal twin
            journal_id=int(request.form.get("journal_id"))
            journal_name=request.form["journal_name"]
            indexing=request.form["indexing"]
            impact_factor=float(request.form.get("impact_factor"))

            # dis where you input the manuscript twin
            paper_id=int(request.form.get("paper_id"))
            title=request.form["title"]
            abstract=request.form["abstract"]
            status=request.form["status"]
            submission_date=request.form["submission_date"]
        except (ValueError, TypeError):
            return"Error: Journal Id and Paper Id must be a whole number twin and Impact factor needs to be a decemal twin"

        do_stuff.execute(
            "INSERT INTO journals(journal_id, journal_name, indexing, impact_factor) " \
            "VALUES (%s, %s, %s, %s)",(journal_id, journal_name, indexing, impact_factor)
        )

        do_stuff.execute("INSERT INTO manuscripts(paper_id, title, abstract, status, journal_id, submission_date) " \
        "VALUES (%s, %s, %s, %s, %s, %s)",(paper_id, title, abstract, status, journal_id, submission_date))


        watchlistvar.commit()
        print("your input was added twin \n")# from first code in python

        do_stuff.close()
        watchlistvar.close()
        return redirect("/")
    
    do_stuff.execute("SELECT journal_id, journal_name FROM journals")
    journalsvar=do_stuff.fetchall()

    do_stuff.close()
    watchlistvar.close()
    return render_template("create.html", journalsvar=journalsvar)

@app.route("/update/<int:paper_id>", methods=["GET", "POST"])
def update(paper_id):
    watchlistvar=connection()
    do_stuff=watchlistvar.cursor()

    if request.method=="POST":
        n_stat=request.form["status"]
        n_date=request.form["submission_date"]
        do_stuff.execute(
            "UPDATE manuscripts SET status=%s, submission_date=%s WHERE paper_id=%s",
            (n_stat, n_date, paper_id)
        )
        watchlistvar.commit()
        do_stuff.close()
        watchlistvar.close()
        return redirect("/")
    
    do_stuff.execute("SELECT * FROM manuscripts WHERE paper_id=%s", (paper_id,))
    papervar=do_stuff.fetchone()

    do_stuff.close()
    watchlistvar.close()
    return render_template("update.html", papervar=papervar)

@app.route("/delete/<int:paper_id>")
def delete(paper_id):
    watchlistvar=connection()
    do_stuff=watchlistvar.cursor()

    do_stuff.execute("DELETE FROM manuscripts WHERE paper_id=%s", (paper_id,))
    watchlistvar.commit()

    do_stuff.close()
    watchlistvar.close()
    return redirect("/")


if __name__=="__main__":
    app.run(debug=True)