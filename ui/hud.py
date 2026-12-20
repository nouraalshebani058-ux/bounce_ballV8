import pygame
def text(surf,font,msg,pos,color=(245,239,215)):
    surf.blit(font.render(str(msg),True,color),pos)
def panel(surf,rect,alpha=210):
    p=pygame.Surface((rect[2],rect[3]),pygame.SRCALPHA)
    pygame.draw.rect(p,(12,25,35,alpha),(0,0,*p.get_size()),border_radius=16)
    pygame.draw.rect(p,(235,194,116,220),(0,0,*p.get_size()),2,border_radius=16)
    surf.blit(p,rect[:2])
