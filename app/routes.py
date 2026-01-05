from flask import current_app as app, render_template,Blueprint,request,redirect,url_for,flash,session
from app import db,mail
from .models import Contact,User,Blog,Comment
from .decorators import *
from .forms import LoginForm,BlogForm,CommentForm,RegistrationForm
from passlib.hash import sha256_crypt
from sqlalchemy import func
from sqlalchemy.orm import exc
from flask_mail import Message


views = Blueprint('views', __name__)



#Home
@views.route('/')
def index():
    recent_blogs = Blog.query.order_by(Blog.id.desc()).limit(5).all()
    return render_template('index.html', title='Home', recent_blogs=recent_blogs)




#Contact
@views.route('/contact',methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        email = request.form['email']
        message = request.form['message']

        # Form verilerini veritabanına kaydet
        new_callback = Contact(name=name, phone=phone, email=email, message=message)
        db.session.add(new_callback)
        db.session.commit()
        flash("Mesajınız başarıyla gönderildi ✔️","success")
        
        return redirect(url_for("views.index"))

    return render_template('contact.html', title='Contact')




#Login
@views.route('/login',methods = ["GET","POST"])
@logout_required
def login():
    
    if request.method == "POST":
        username = request.form['username']
        password_entered = request.form['password']
        
        result = db.session.query(User).filter_by(username=username).first()
        if result:
            data = db.session.query(User).filter_by(username=username).first()
            real_password = data.password_hash
            if sha256_crypt.verify(password_entered,real_password):
                flash("Başarıyla giriş yapıldı ✔️","success")
                session["logged_in"] = True
                session["username"] = username
                return redirect(url_for("views.index"))
            else:
                flash("Yanlış şifre girildi!","danger")
                return redirect(url_for("views.login"))
        else:
            flash("Yanlış kullanıcı adı girildi!","danger")
            return redirect(url_for("views.login"))
    
    
    return render_template('login.html', title='Login')




#Register
@views.route('/register',methods=['GET', 'POST'])
@logout_required
def register():
    form = RegistrationForm()
    if request.method == "POST" and form.validate_on_submit():
        
        username = request.form['username']
        email = request.form['email']
        password_hash = sha256_crypt.encrypt(request.form['password'])
        
        # Kullanıcı adı ve e-posta kontrolü
        user_by_username = User.query.filter_by(username=username).first()
        user_by_email = User.query.filter_by(email=email).first()
        
        if user_by_username:
            flash("Bu kullanıcı adı zaten kullanılmış. Lütfen başka bir kullanıcı adı seçin. ❌", "danger")
            return render_template('register.html', title='Register', form=form)
        
        if user_by_email:
            flash("Bu e-posta zaten kullanılmış. Lütfen başka bir e-posta adresi kullanın. ❌", "danger")
            return render_template('register.html', title='Register', form=form)

        new_user = User(username=username, email=email, password_hash=password_hash)
        db.session.add(new_user)
        db.session.commit()
        
        flash("Kayıt başarıyla tamamlandı ✔️", "success")
        return redirect(url_for("views.login"))
    
    elif request.method == "POST":
        flash("Kayıt tamamlanamadı! Bilgilerin doğru ve şifrenizin eşleştiğinden emin olun. ❌", "danger")
        return render_template('register.html', title='Register', form=form)

    return render_template('register.html', title='Register', form=form)


#Logout
@views.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("views.index"))




#Blogs
@views.route("/blogs", methods=["GET"])
def blogs():
    selected_category = request.args.get('category')
    selected_author = request.args.get('author')

    categories = db.session.query(Blog.category).distinct().all()
    categories = [category[0] for category in categories]  # Kategorileri listeye çevir

    authors = db.session.query(Blog.author).distinct().all()
    authors = [author[0] for author in authors]  # Yazarları listeye çevir

    query = Blog.query

    if selected_category:
        query = query.filter_by(category=selected_category)
    if selected_author:
        query = query.filter_by(author=selected_author)

    blogs = query.order_by(Blog.id.desc()).all()

    return render_template("blogs.html", blogs=blogs, categories=categories, authors=authors, selected_category=selected_category, selected_author=selected_author)

    



#AddBlog
@views.route("/addblog", methods=["GET", "POST"])
def addblog():
    form = BlogForm()
    if request.method == "POST" and form.validate():
        title = form.title.data
        category = form.category.data
        content = form.content.data

        new_blog = Blog(
            title=title,
            category=category,
            content=content,
            author=session["username"]
        )

        db.session.add(new_blog)
        db.session.commit()
        
        # Yeni blog yayınlandığında e-posta gönder
        #send_new_blog_email(new_blog)

        flash("Blog başarıyla yayınlandı 💡", "success")
        return redirect(url_for("views.profile"))

    if form.errors:
        flash("Formda hatalar var. Lütfen kontrol edin.", "danger")

    return render_template('addblog.html', title='Addblog', form=form)

   





#Blog Delete
@views.route("/delete/<string:id>")
@login_required
def delete_blog(id):
    try:
        # İlgili blogu ve ona bağlı tüm yorumları sorgula ve sil
        blog = Blog.query.filter_by(id=id, author=session["username"]).first()

        if blog:
            # İlgili bloga ait yorumları sil
            Comment.query.filter_by(blog_id=blog.id).delete()

            # Blogu sil
            db.session.delete(blog)
            db.session.commit()

            flash("Blog başarıyla silindi!", "success")
            return redirect(url_for("views.profile"))
        else:
            flash("Bu blog yazısını silemezsiniz!", "danger")
            return redirect(url_for("views.index"))

    except exc.NoResultFound:
        flash("Silme işlemi sırasında bir hata oluştu!", "danger")
        return redirect(url_for("views.index"))
        
        



#Blog Update
@views.route("/edit/<string:id>",methods = ["GET","POST"])
@login_required
def update(id):
    if request.method == "GET":
        blog_update = db.session.query(Blog).filter_by(id=id, author=session["username"]).first()
       
        if blog_update == 0:
            flash("Bunu yapamazsınız!","danger")
            return redirect(url_for("views.index"))
        else:
            form = BlogForm(obj=blog_update)
            return render_template("updateblog.html",form=form)
        
    else:
        #Post request
        form = BlogForm(request.form)
        blog_update = db.session.query(Blog).filter_by(id=id, author=session["username"]).first()
        
        blog_update.title = form.title.data
        blog_update.category = form.category.data
        blog_update.content = form.content.data
        
        db.session.commit()
        
        flash("Blog başarıyla güncellendi! ✔️","success")
        return redirect(url_for("views.profile"))    




#Blog Details
@views.route("/blog/<string:id>", methods=['GET', 'POST'])
def blog(id):
    blogid = db.session.query(Blog).filter_by(id=id).first()
    form = CommentForm()

    if form.validate_on_submit():
        new_comment = Comment(
            blog_id=blogid.id,
            content=form.comment.data,
            author=form.author.data
        )
        db.session.add(new_comment)
        db.session.commit()
        flash('Yorumunuz başarıyla eklendi ✔️', 'success')
        return redirect(url_for('views.blog', id=id))

    if blogid:
        return render_template("blog.html", blogid=blogid, form=form)
    else:
        return render_template("blog.html")




#Profile Route for viewing other users
@views.route("/profile/<username>", methods=["GET"])
def view_profile(username):
    user = db.session.query(User).filter_by(username=username).first()
    if user:
        userblogs = db.session.query(Blog).filter_by(author=username).all()
        total_likes = db.session.query(func.sum(Blog.likes)).filter_by(author=username).scalar() or 0
        return render_template("profile.html", user=user, userblogs=userblogs, total_likes=total_likes, view_only=True)
    else:
        flash('User not found', 'danger')
        return redirect(url_for('views.profile'))


#Profile
@views.route("/profile")
@login_required
def profile():
    user = db.session.query(User).filter_by(username=session["username"]).first()
    username = session["username"] 
    if user:
        userblogs= db.session.query(Blog).filter_by(author=session["username"]).all()
        total_likes = db.session.query(func.sum(Blog.likes)).filter_by(author=username).scalar() or 0
        return render_template("profile.html",user = user,userblogs = userblogs, total_likes=total_likes)
    else:
        return render_template('profile.html', title='Profile')
    




#Search URL
@views.route("/search",methods = ["GET","POST"])
def search():
    if request.method == "GET":
        return redirect(url_for("views.index"))
    else:
        keyword = request.form.get("keyword")
        blogs = db.session.query(Blog).filter(Blog.title.like(f"%{keyword}%")).all()
        
        if blogs == 0:
            flash("Herhangi bir blog bulunamadı! ✔️","warning")
            return redirect(url_for("views.blogs"))
        else:
            return render_template("blogs.html",blogs = blogs)    
        
        
        
        



#Like Button
@views.route("/like/<int:id>", methods=['POST'])
def like_post(id):
    blogid = Blog.query.get(id)
    blogid.likes += 1
    db.session.commit()
    return redirect(url_for('views.blog', id=id))




#Mail
def send_new_blog_email(blog):
    users = User.query.all()
    with mail.connect() as conn:
        for user in users:
            msg = Message("Yeni Blog Yayını", recipients=[user.email])
            msg.body = f"Merhaba {user.username},\n\nYeni bir blog yazısı yayınlandı: {blog.title}\n\nİçeriği görmek için buraya tıklayın: {url_for('views.blog', id=blog.id, _external=True)}"
            
 

            