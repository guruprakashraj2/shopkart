from django.shortcuts import render, redirect, get_object_or_404
from .models import *
from .models import Cart
from django.http import JsonResponse
from django import forms
from shop.form import CustomUserForm
from django.contrib import messages
from django.contrib.auth import authenticate,login,logout
import json


def home(request):
    trending_products = Product.objects.filter(trending=True) # show top 8
    return render(request, "shop/index.html", {
        "products": trending_products
    }) 
def cart_page(request):
    if request.user.is_authenticated:
      cart=Cart.objects.filter(user=request.user)
      return render(request,"shop/cart.html",{"cart":cart})
    else:
      return redirect("/")
def favviewpage(request):
  if request.user.is_authenticated:
    fav=Favourite.objects.filter(user=request.user)
    return render(request,"shop/fav.html",{"fav":fav})
  else:
    return redirect("/")
def remove_fav(request,fid):
  item=Favourite.objects.get(id=fid)
  item.delete()
  return redirect("/favviewpage")
 
  
def add_to_cart(request):
   if request.headers.get('x-requested-with')=='XMLHttpRequest':
    if request.user.is_authenticated:
      data=json.load(request)
      product_qty=data['product_qty']
      product_id=data['pid']
      #print(request.user.id)
      product_status=Product.objects.get(id=product_id)
      if product_status:
        if Cart.objects.filter(user=request.user.id,product_id=product_id):
          return JsonResponse({'status':'Product Already in Cart'}, status=200)
        else:
          if product_status.quantity>=product_qty:
             Cart.objects.create(user=request.user,product_id=product_id,product_qty=product_qty)
             return JsonResponse({'status':'Product Added to Cart'}, status=200)
          else:
            return JsonResponse({'status':'Product Stock Not Available'}, status=200)
    else:
      return JsonResponse({'status':'Login to Add Cart'}, status=200)
   else:
    return JsonResponse({'status':'Invalid Access'}, status=200)
 
def login_page(request):
  if request.user.is_authenticated:
    return redirect("/")
  else:
    if request.method=='POST':
      name=request.POST.get('username')
      pwd=request.POST.get('password')
      user=authenticate(request,username=name,password=pwd)
      if user is not None:
        login(request,user)
        messages.success(request,"Logged in Successfully")
        return redirect("/")
      else:
        messages.error(request,"Invalid User Name or Password")
        return redirect("/login")
    return render(request,"shop/login.html")
def logout_page(request):
  if request.user.is_authenticated:
    logout(request)
    messages.success(request,"Logged out Successfully")
  return redirect("/")
   
def register(request):
  form=CustomUserForm()
  if request.method=='POST':
    form=CustomUserForm(request.POST)
    if form.is_valid():
      form.save()
      messages.success(request,"Registration Success You can Login Now..!")
      return redirect('/login')
  return render(request,"shop/register.html",{'form':form})
 

def collections(request):
    categories = Category.objects.filter(status=0)
    return render(request, "shop/collections.html", {"categories": categories})

# ✅ Corrected this function to use 'slug' instead of 'name'
def collectionsview(request, slug):
    try:
        category = Category.objects.get(slug=slug, status=0)
    except Category.DoesNotExist:
        messages.warning(request, "No such category found")
        return redirect('collections')

    products = Product.objects.filter(category=category, status=0)

    return render(request, "shop/products/index.html", 
    {
        "products": products,
        "category_name": category.name,
        "category_slug": category.slug
    })

# ✅ Already correct and using slugs
def product_details(request, cname, pslug):
    if Category.objects.filter(slug=cname, status=0).exists():
        if Product.objects.filter(slug=pslug, status=0).exists():
            product = Product.objects.get(slug=pslug, status=0)
            return render(request, "shop/products/product_detail.html", {"products": product})
        else:
            messages.error(request, "No Such Product Found")
            return redirect('collections')
    else:
        messages.error(request, "No Such Category Found")
        return redirect('collections')
def remove_cart(request,cid):
  cartitem=Cart.objects.get(id=cid)
  cartitem.delete()
  return redirect("/cartpage")
def fav_page(request):
   if request.headers.get('x-requested-with')=='XMLHttpRequest':
    if request.user.is_authenticated:
      data=json.load(request)
      product_id=data['pid']
      product_status=Product.objects.get(id=product_id)
      if product_status:
         if Favourite.objects.filter(user=request.user.id,product_id=product_id):
          return JsonResponse({'status':'Product Already in Favourite'}, status=200)
         else:
          Favourite.objects.create(user=request.user,product_id=product_id)
          return JsonResponse({'status':'Product Added to Favourite'}, status=200)
    else:
      return JsonResponse({'status':'Login to Add Favourite'}, status=200)
   else:
    return JsonResponse({'status':'Invalid Access'}, status=200)
 