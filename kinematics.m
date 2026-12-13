% Offline analytic check. MATLAB with readtable and jsondecode.
root=fileparts(mfilename('fullpath'));
c=jsondecode(fileread(fullfile(root,'design.json')));
a=readtable(fullfile(root,'results','twin.csv'));
X=c.base_half_span_mm; W=c.shank_mm; P=c.pad_mm; L=c.link_mm;
opening=2*X-W-2*P;
theta=asin((opening-c.cube_mm)/(2*L));
fprintf('Opening %.2f mm, angle %.4f deg, static minimum %.3f N per side\n',opening,rad2deg(theta),c.mass_g*.00981/(2*c.mu));
gap=opening-L*(sin(a.L_rad)+sin(a.R_rad));
t=a.t_s; subplot(3,1,1);plot(t,gap);ylabel('Gap / mm');grid on
subplot(3,1,2);plot(t,a.L_N,t,a.R_N,'--');ylabel('Force / N');grid on
subplot(3,1,3);plot(t,a.stage_mm,t,a.lift_mm,'--');legend('Stage','Block');ylabel('Lift / mm');xlabel('Time / s');grid on
