from . import register, profile, catalog, cart, payment

def setup_routers(dp):
    dp.include_router(register.router)
    dp.include_router(profile.router)
    dp.include_router(catalog.router)  
    dp.include_router(cart.router)
    dp.include_router(payment.router)
